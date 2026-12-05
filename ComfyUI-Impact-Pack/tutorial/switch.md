# Switch (Any) / InversedSwitch (Any)

`Switch (Any)` (`ImpactSwitch`) passes on one of several inputs. `Inversed Switch (Any)` (`ImpactInversedSwitch`) sends one input to one of several outputs. In both, the number `select` makes the choice, and the values can be of any type. Together they let one number choose which part of a workflow runs.

## Switch (Any)

`Switch (Any)` passes on the input that `select` names.

* It starts with one input, `input1`. Linking the last input adds the next one, and unlinking an input removes it. The first link sets the type of all inputs and of `selected_value`, which then shows that type as its name, such as `IMAGE`.
* `select` is the number of the input, from 1: 2 passes on `input2`. A bar after the label of that input shows which input the switch passes on. With a link at `select`, a fainter bar shows the input that the last run took. [Switches](logic.md#switches) explains the bar.
* The page keeps the widget no higher than the number of linked inputs. A number linked to `select` can be higher. Since V9.5 an `ImpactInt` linked to `select` cannot: it takes the range of the switch, see [ImpactInt on the select of a switch](logic.md#impactint-on-the-select-of-a-switch).
* Only the selected input runs. The nodes that feed the other inputs do not run, unless another node needs them.
* `selected_value` is the value of the selected input.
* `selected_label` is the label of the selected slot. Rename a slot with a right click on it and **Rename Slot**. A slot without a new name gives its name, such as `input2`. With the setting **Name inputs after the connected node** on, a link labels the slot after the linked node, as [Switches](logic.md#switches) shows.
* `selected_index` is the value of `select`.
* When the selected input has no link, the switch returns `None`, and `selected_label` is empty. When the node of the selected input gives `None`, the switch passes the `None` on. A node that takes the `None` usually fails. [When the switch returns None](logic.md#when-the-switch-returns-none) shows the mark that the page then puts on the switch, and `ImpactIfNone` tests for `None`.
* `Switch (latent/legacy)` (`LatentSwitch`) and `Switch (SEGS/legacy)` (`SEGSSwitch`) are the same node under older IDs. Use `Switch (Any)` in a new workflow.

[![Switch (Any) passes on the second of three pictures](switch-simple-v2.png)](switch-simple-v2.png)

* Three `Load Image` nodes give three pictures to `input1`, `input2` and `input3`.
* `select` is 2, so the switch passes on the picture of `input2`, and the bar stands after `input2`. The preview shows that picture.
* `selected_label` gives `input2`, and `selected_index` gives 2.
* Set `select` to 1 or 3 to pass on another picture.


## InversedSwitch (Any)

`Inversed Switch (Any)` sends `input` to the output that `select` names.

* It starts with one output, `output1`. Linking the last output adds the next one. The first link sets the type of the input and the outputs.
* `select` is the number of the output, from 1: 2 sends the input to `output2`.
* Since V9.5, a bar before the label of that output shows where the input goes, and a light band runs behind that row. With a link at `select`, no output has the bar before the first run, and a fainter bar then shows the output that the last run sent to.
* The other outputs give nothing. The nodes behind them, and the nodes after those, do not run. This is not an error. To pass on the result of the branch that ran, end the branches in one `Switch (Any)` with the same `select`, as [select_on_execution](#select_on_execution) shows.

[![Inversed Switch (Any) sends a picture to the second of three branches](inversed-switch-simple-v2.png)](inversed-switch-simple-v2.png)

* `Load Image` gives one picture to `input`. `output1` goes to `Invert Image Colors`, `output2` to `Detect Edges (Canny)` and `output3` to `Blur Image`. A `Preview Image` follows each of them.
* `select` is 2, so only `Detect Edges (Canny)` gets the picture, and its preview shows the edges. The bar stands before `output2`.
* `Invert Image Colors` and `Blur Image` do not run, and their previews stay empty.


## Select a branch from one of its nodes

Since V9.5, a node that is linked to a switch can select itself there. Select the node, and the selection toolbox above it has one more button, a selector switch with the tooltip `Impact: Select in the linked switches`.

* The button shows on a node whose output goes into an input of `Switch (Any)` or of a legacy switch, and on a node that an output of `Inversed Switch (Any)` feeds.
* Linked to one switch, a click on the button sets the `select` of that switch to the node.
* Linked to several switches, the button opens a menu at the pointer: `All`, then a row for each switch with what it would select, such as `Switch (Any): input2`. A row that is selected already is dimmed.
* A node between an `Inversed Switch (Any)` and a `Switch (Any)` gets both in the menu. `All` then selects the whole branch: the one sends to it, and the other takes it.
* A switch whose `select` has a link is left out, because the linked number decides there.
* Only a direct link counts. A node that reaches the switch through a `Reroute` or through another switch has no button.
* A pick is one undo step: Ctrl+Z takes it back.
* A click on a node still only selects it. Nothing changes in a switch until you press the button.
* The button is a command of ComfyUI, so you can give it a key in the keybinding settings, and the key works for the selected nodes also when the toolbox is turned off.
* The tooltip shows in English, Korean and Chinese.

[![The button of the selection toolbox selects a node in both switches](../video/switch-toolbox.gif)](../video/switch-toolbox.mp4)

* In the video, `Inversed Switch (Any)` sends the picture to `output1` and `Switch (Any)` takes `input1`, so **Run** shows the picture of `Invert Image Colors`.
* `Detect Edges (Canny)` is selected. The button opens the menu with `All`, `Inversed Switch (Any): output2` and `Switch (Any): input2`.
* `All` sets both switches to 2, and the bars move to `output2` and `input2`. **Run** then shows the edges.
* Click the picture for the video file.

[![The button in the selection toolbox of the selected node, with its tooltip](switch-toolbox-button.png)](switch-toolbox-button.png)

* The button is the last one before the three dots.

[![After All, both switches select the Canny branch](switch-toolbox-picked.png)](switch-toolbox-picked.png)

* The picture holds the workflow of the video after the pick. The example image is [sam-two-people.png](../images/sam-two-people.png).


## sel_mode

`sel_mode` sets when a switch reads `select`.

* `select_on_execution`, the default: the switch reads `select` when it runs. Link any node that gives an `INT` to `select`, also a node that computes the number from a result of the same workflow.
  * An output node inside a branch that is not selected, such as a preview between `Inversed Switch (Any)` and `Switch (Any)`: on ComfyUI v0.3.67 or later it does not run, its preview stays empty, and `Switch (Any)` passes on the branch that ran. On older ComfyUI it stops `Switch (Any)` as well: there, mute such nodes (Ctrl+M) or remove them.
* `select_on_prompt`: the server reads `select` when it receives the prompt, and removes the links that are not selected before anything runs. This mode is for ComfyUI before v0.1.0 (August 2024), which could not skip a branch while it ran. Use `select_on_execution` in a new workflow.

### select_on_execution

[![Inversed Switch (Any) and Switch (Any) run one of two branches, with a preview in each branch](select_on_execution-v2.png)](select_on_execution-v2.png)

* `Inversed Switch (Any)` sends the picture to `Detect Edges (Canny)` or to `OpenPose Pose`, and `Switch (Any)` takes the result of the same branch. One `ImpactInt`, titled `select`, gives the number to both switches.
* `select` is 2, so `OpenPose Pose` runs and `Detect Edges (Canny)` does not. The last preview shows the pose.
* Each branch has a `Preview Image` of its own. The one in the Canny branch stays empty, and `Switch (Any)` still passes on the pose.
* `OpenPose Pose` is a node of [comfyui_controlnet_aux](https://github.com/Fannovel16/comfyui_controlnet_aux).

### A number that the workflow computes

[![The number of faces that a detector finds chooses the text that Switch (Any) passes on](select_on_execution-computed.png)](select_on_execution-computed.png)

* `BBOX Detector (SEGS)` looks for faces in the picture with `bbox/face_yolov8m.pt`. `SEGSPreview` shows the two faces it found.
* `Count Elts in SEGS` gives the number of SEGS, here 2, and that number goes to `select`.
* Three `Text` nodes hold a text for one, two and three faces. The switch passes on the second one, `photo of a couple`.
* Only `select_on_execution` can use such a number. With `select_on_prompt`, the server reads `select` before any node runs.
* The example image is [sam-two-people.png](../images/sam-two-people.png).

### select_on_prompt

[![The two branches with select_on_prompt and select 1](select_on_prompt-v2.png)](select_on_prompt-v2.png)

* This is the workflow of [select_on_execution](#select_on_execution) without the previews in the branches, with both switches set to `select_on_prompt` and the `ImpactInt` at 1.
* The server reads the 1 from the `ImpactInt` when it receives the prompt. It removes the link from `output2` to `OpenPose Pose` and the link at `input2` of `Switch (Any)`. `OpenPose Pose` is then not part of the prompt and does not run at all.
* The preview shows the edges of `Detect Edges (Canny)`.
* In this mode, keep previews and other output nodes out of the branches. The server removes the input of a branch that is not selected. A node there that an output still needs fails with **Required input missing**, and the page frames it in red.
* The server reads `select` from the widget of the switch, or from the widget of an `ImpactInt` linked to it. `Switch (Any)` also takes the `select` of another `Switch (Any)` whose `selected_index` is linked to it. With another node linked to `select`, `select_on_prompt` removes nothing, and the switches choose when they run.
* A `Remote Int (on prompt)` can set `select` before the server reads it. See [Remote Boolean (on prompt) and Remote Int (on prompt)](logic.md#remote-boolean-on-prompt-and-remote-int-on-prompt).
