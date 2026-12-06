# Logic and flow control

These nodes hold values, compare them and choose with the result: which value goes on, which input a switch passes on, and which nodes run. Some of them act on the page or the queue instead of returning a value. They set a widget, mute a node or queue the workflow again, for work that spans several prompts. The pack calls its logic nodes experimental.


## Values

`ImpactInt`, `ImpactFloat` and `ImpactBoolean` each hold one value in a widget and return it. Set a value once and link it to every node that needs it.

* `ImpactInt` holds a whole number from 0 up, 0 by default. It cannot hold a negative number.
* `ImpactFloat` holds a decimal number, 1.0 by default.
* `ImpactBoolean` holds true or false, false by default.
* Two inputs are read when the prompt is queued, before any node runs. One is the `select` of a switch in `select_on_prompt` mode, see [sel_mode](switch.md#sel_mode). The other is the `seed` of a wildcard node in `populate` mode, see [ImpactWildcard](ImpactWildcard.md). A linked `ImpactInt` works there, because the pack reads its widget. A number that another node computes is not known at that time.

[![ImpactInt, ImpactFloat and ImpactBoolean with the value each gives](../workflow/logic-values.png)](../workflow/logic-values.png)

* Each node gives the value of its widget: 768, 6.5 and true. `Preview as Text` shows them.

### ImpactInt on the select of a switch

Since V9.5, an `ImpactInt` that is linked to the `select` of a switch takes the range of that `select`. One `ImpactInt` can then set several switches together without naming an input that a switch does not have.

* It holds for `Switch (Any)`, the legacy switches and `Inversed Switch (Any)`. The range goes from 1 to the number of linked inputs, or of linked outputs for `Inversed Switch (Any)`.
* A new `ImpactInt` holds 0. When you link it to `select` it becomes 1, and a number above the range comes down to its top.
* Linked to the `select` of several switches, it takes the smallest of their ranges. When a switch gets or loses an input, the range follows. Without a switch left, it is the range of the node again, from 0.
* Only a direct link to `select` counts, not one through a `Reroute` or into a subgraph. An `ImpactInt` linked to another input of a switch keeps its range.
* Only `ImpactInt` takes the range. The core `Int` node linked to `select` takes any number, also one without an input. [When the switch returns None](#when-the-switch-returns-none) shows what the switch then does.
* A workflow that was saved with a number outside the range loads with that number. The range holds from the next change on.
* Up to V9.4, an `ImpactInt` on `select` takes any number from 0.

[![An ImpactInt linked to the select of two switches takes their range](../video/impactint-range.gif)](../video/impactint-range.mp4)

* In the video, a new `ImpactInt` holds 0. Linked to the `select` of the `Switch (Any)` with three inputs, it becomes 1 and takes the range 1 to 3.
* It is then linked to the `select` of the `Inversed Switch (Any)` too, so one number sets both switches.
* 9 typed into it becomes 3. **Run** sends the picture through `Blur Image`, the third branch. With `select` linked, a fainter bar marks the output and the input that the run took.
* Click the picture for the video file.

### String Selector

`String Selector` (`ImpactStringSelector`) returns one part of the text in `strings`. `select` picks the part, and the first part is 0.

* `multiline` `disabled`: each line is a part. Empty lines count too.
* `multiline` `enabled`: a line that starts with `#` starts a part, and the part goes on until the next such line. The `#` is removed, and the rest of that line stays in the result. Lines before the first `#` line are a part of their own.
  * Empty lines and spaces at the start and end of a part are dropped. A space right after the `#` stays: `# block A` gives ` block A`.
* A `select` past the last part starts again at the first. With three parts, 3 selects the first part.
* Link an `INT` to `select` to pick a part by a computed number.

[![String Selector picks a line or a block of three prompts](../workflow/logic-string-selector.png)](../workflow/logic-string-selector.png)

* The text holds three prompts, each under a line that starts with `#`. The three selectors take it at `strings`.
* `multiline` `disabled` with `select` 1 gives the second line, `a woman in a red coat on a city street at night`. The `#` lines count as lines.
* `multiline` `enabled` with `select` 1 gives the second block: `landscape` and the line under it, without the `#`.
* `select` 3 with three blocks starts again at the first block, `portrait`.

### ImpactConvertDataType

`ImpactConvertDataType` takes a value of any type and returns it as `STRING`, `FLOAT`, `INT` and `BOOLEAN` at once.

* A value whose text is a decimal number, such as `1.5` or `-3`, gives that number. `INT` drops the decimals, so 1.5 gives 1 and -1.5 gives -1. `BOOLEAN` is true for every number except 0.
* The text `false`, in any case, and the boolean false give 0 and false.
* Any other value gives 1 and true. This includes an empty text and the text `1e5`.
* `STRING` is the value as text.

[![ImpactConvertDataType turns the text -1.5 into four types](../workflow/logic-convert.png)](../workflow/logic-convert.png)

* The text `-1.5` comes out as the `STRING` `-1.5`, the `FLOAT` -1.5, the `INT` -1 and the `BOOLEAN` true.


## Comparing and deciding

### ImpactCompare

`ImpactCompare` compares `a` with `b` and returns a `BOOLEAN`.

* `cmp` sets the test: `a = b`, `a <> b` for not equal, `a > b`, `a < b`, `a >= b` and `a <= b`.
* `tt` is always true and `ff` always false, whatever `a` and `b` hold.
* `a` and `b` take any type. The first link to one of them sets the type of both.
* Compare values of one kind. A number and a text are never equal. The four tests with `>` or `<` stop the run with an error when one value is a number and the other a text.

[![ImpactCompare with four tests of 1024 and 768](../workflow/logic-compare-tests.png)](../workflow/logic-compare-tests.png)

* `a` is 1024 and `b` is 768. Each `ImpactCompare` has another `cmp`.
* `a = b` and `a <= b` give false. `a <> b` and `a > b` give true.

### ImpactLogicalOperators and ImpactNeg

* `ImpactLogicalOperators` combines `bool_a` and `bool_b` with the `operator` `and`, `or` or `xor`. `xor` is true when exactly one of the two is true.
* `ImpactNeg` returns the opposite of `value`.
* Their inputs are sockets only. Link a `BOOLEAN` to each input, from `ImpactBoolean` for a fixed value.

[![ImpactLogicalOperators and ImpactNeg with true and false](../workflow/logic-logical.png)](../workflow/logic-logical.png)

* `bool_a` is true and `bool_b` is false, from two `ImpactBoolean` nodes.
* `and` gives false, `or` gives true and `xor` gives true. `ImpactNeg` turns the true of `bool_a` into false.

### ImpactConditionalBranch and ImpactConditionalBranchSelMode

`ImpactConditionalBranch` returns `tt_value` when `cond` is true and `ff_value` when it is false. The values can be of any type.

* `cond` is a toggle. Link a `BOOLEAN` to it, such as the output of `ImpactCompare`.
* Only the value that the node returns is computed. The nodes that give the other value do not run, unless another node needs them.
* `tt_value` and `ff_value` both need a link. They and the output take the type of the first value you link.

[![ImpactCompare and ImpactConditionalBranch pick a text by the shape of an image](../workflow/logic-compare.png)](../workflow/logic-compare.png)

* `ImpactImageInfo` returns the size of the image. `ImpactCompare` with `a > b` is true when the `width` is greater than the `height`.
* `ImpactConditionalBranch` returns the text `landscape` for such an image, and `portrait` for any other. Link its output where the text is needed, for example to the text of a prompt.
* The example image is [sam-two-people.png](../images/sam-two-people.png).

`ImpactConditionalBranchSelMode` returns the same, with these differences.

* `tt_value` and `ff_value` are optional. When the selected one has no link, the output is `None`.
* Both values are computed before the node chooses, also the one it does not return.
* Despite its name, it has no `sel_mode` widget on current ComfyUI.

[![ImpactConditionalBranchSelMode with and without a link at ff_value](../workflow/logic-branch-selmode.png)](../workflow/logic-branch-selmode.png)

* `cond` is false for both nodes. The first returns its `ff_value`, `a green apple`.
* The second has no link at `ff_value`, so it returns `None`. [ImpactIfNone](#impactifnone) tells such a `None` from a value.

### ImpactIfNone

`ImpactIfNone` tells whether a value exists.

* `bool` is true when `any_input` has a link and its value is not `None`. Otherwise it is false.
* `signal_opt` returns `signal` unchanged.
* Use it after a node that can return `None`, such as `Switch (Any)` with a `select` that points at an input without a link, or `ImpactConditionalBranchSelMode` without the selected value.
* A value that a `Control Bridge` or an `Inversed Switch (Any)` stops is not `None`. `ImpactIfNone` then does not run at all.

[![ImpactIfNone after a switch that gives a value and after one that gives None](../workflow/logic-ifnone.png)](../workflow/logic-ifnone.png)

* Both switches take the same text at `input1`. The first selects `input1` and gives the text, so `bool` is true. The bar stands after its `input1`.
* The second selects `input2`, which has no link. It gives `None`, so `bool` is false. Its `select` comes from a link, so the fainter bar after `input2` shows what the last run took.
* The `select` widget of `Switch (Any)` goes only up to the number of linked inputs. A `select` from a link can name an input without a link. Here the `ImpactInt` holds 2, a number that the workflow was saved with. Since V9.5 an `ImpactInt` on `select` no longer takes a typed 2 here, see [ImpactInt on the select of a switch](#impactint-on-the-select-of-a-switch): to build this by hand, link the core `Int` node.

### SEGS isn't Empty

`SEGS isn't Empty` (`ImpactIsNotEmptySEGS`) is true when the `SEGS` holds at least one SEG. Give it the output of a detector to choose another path when the detector found nothing.

[![SEGS isn't Empty and ImpactConditionalBranch fall back to a person detector](../workflow/logic-branch.png)](../workflow/logic-branch.png)

* `SEGS isn't Empty` tells whether the `BBOX Detector (SEGS)` found a face.
* `ImpactConditionalBranch` returns the faces when it did. When it did not, the branch returns the people that the `SEGM Detector (SEGS)` finds.
* The `SEGM Detector (SEGS)` and its `UltralyticsDetectorProvider` run only when no face was found, because the branch computes only the value it returns.
* `Count Elts in SEGS` and `Preview as Text` show the number of SEGs that the branch returns. In a real workflow, a detailer takes the `SEGS` of the branch.
* The example image is [sam-two-people.png](../images/sam-two-people.png).

### MASK isn't Empty

Since V9.5, `MASK isn't Empty` (`ImpactIsNotEmptyMask`) is true when the mask has at least one pixel that is not 0, and false for a black mask. Give it a mask to skip the work on a picture where nothing is masked.

* A mask batch is true when any mask of the batch has such a pixel.
* A faint pixel counts too. To count faint values as black, put [ToBinaryMask](masks.md#tobinarymask) before it.
* Up to V9.4, `MASK to SEGS` with `combined` on and `SEGS isn't Empty` after it give the same answer.

The workflow below inpaints the area that is painted in the mask editor of `Load Image`, and passes a picture without a mask on as it is.

[![MASK isn't Empty and ImpactConditionalBranch inpaint the area painted in the mask of Load Image](../workflow/logic-mask-isnt-empty.png)](../workflow/logic-mask-isnt-empty.png)

* `Load Image` loads [sam-rough-top.png](../images/inputs/sam-rough-top.png): the photo [sam-two-people.png](../images/sam-two-people.png) with a rough mask painted over the top of the woman.
* `VAE Encode (for Inpainting)`, `KSampler` and `VAE Decode` paint the prompt `photo of a woman wearing a red knitted sweater, in a park` into the mask, with the inpainting model `SD1.5/epicrealism_v10-inpainting.safetensors`.
* `MASK isn't Empty` is true, so `ImpactConditionalBranch` returns the inpainted picture.

[![The same workflow with a picture without a mask returns the picture as it was](../workflow/logic-mask-isnt-empty-skip.png)](../workflow/logic-mask-isnt-empty-skip.png)

* The same workflow with [sam-two-people.png](../images/sam-two-people.png), which has no mask. For such a picture `Load Image` gives a black mask, so `MASK isn't Empty` is false and the branch returns the picture of `Load Image`.
* The six nodes from `Load Checkpoint` to `VAE Decode` do not run, and the model is not loaded, because the branch computes only the value it returns.
* Without the branch, the picture without a mask is encoded, sampled for all its steps and decoded. Nothing is painted, and the pass through the VAE still changes most of its pixels a little.
* Put the two pictures into `ComfyUI/input`.

### ImpactMinMax

`ImpactMinMax` returns the greater of `a` and `b` with `mode` at `max`, and the smaller with `min`.

* The output is an `INT` socket, but the node does not convert the value. With two floats it returns a float, so give it whole numbers.

[![ImpactMinMax gives the longer and the shorter side of a picture](../workflow/logic-minmax.png)](../workflow/logic-minmax.png)

* `ImpactImageInfo` gives the `width` 1024 and the `height` 576 of the picture. Both `ImpactMinMax` nodes take the width at `a` and the height at `b`.
* `max` gives 1024, the longer side. `min` gives 576, the shorter side.
* The example image is [sam-two-people.png](../images/sam-two-people.png).


## Switches

* `Switch (Any)` passes on one of its inputs, and `Inversed Switch (Any)` sends its input to one of its outputs. [Switch (Any) / InversedSwitch (Any)](switch.md) explains them and `sel_mode`.
* `Switch (Any)` has two more outputs. `selected_label` gives the label of the selected input slot, and `selected_index` gives the value of `select`.
* A bar after the label of an input shows the input that `Switch (Any)` passes on, and a light band runs behind that row. The bar follows `select` when you change it. It shows with and without **Modern Node Design (Nodes 2.0)**. `Switch (latent/legacy)` and `Switch (SEGS/legacy)` have the bar too. Since V9.5, `Inversed Switch (Any)` has it before the label of the output that it sends to.
* When `select` has a link, the number is known only when the switch runs. Before the first run, no input has the bar. After a run, a fainter bar and band show the input that this run took. The next run can take another input.
* A collapsed switch shows no bar. Zoomed far out, where the canvas hides the labels, the bar is hidden too.
* Since V9.5, a node that is linked to a switch can select itself there with a button of the selection toolbox. See [Select a branch from one of its nodes](switch.md#select-a-branch-from-one-of-its-nodes).
* With **Settings** > **Impact Pack** > **Switch (Any)** > **Name inputs after the connected node** on, a link to an input without a label labels that input `<number> - <title of the linked node>`, such as `2 - landscape: 768 x 512` in the picture below. `selected_label` gives that label. The setting is off by default.
* The setting never changes a label that you typed, and loading a workflow changes no label. When you remove a link in the middle, the labels of the inputs below it take their new numbers.

### Legacy switches

`Switch (latent/legacy)` (`LatentSwitch`) and `Switch (SEGS/legacy)` (`SEGSSwitch`) are the same node as `Switch (Any)`. They have the same widgets and outputs, take any type, and grow an input as you link one. They keep these node IDs for old workflows. Use `Switch (Any)` in a new workflow.

[![Switch (latent/legacy) chooses between a portrait and a landscape latent](../workflow/logic-latent-switch.png)](../workflow/logic-latent-switch.png)

* `input1` is an empty latent for a portrait of 512 x 768, and `input2` one for a landscape of 768 x 512.
* The picture was taken with **Name inputs after the connected node** on. The two inputs are labelled after the titles of their nodes, `1 - portrait: 512 x 768` and `2 - landscape: 768 x 512`.
* `select` 2 passes on the landscape latent, and the bar stands after `2 - landscape: 768 x 512`. `ImpactLatentInfo` reads its `width` 768 and its `height` 512.

[![Switch (SEGS/legacy) chooses between the faces and the people](../workflow/logic-segs-switch.png)](../workflow/logic-segs-switch.png)

* `input1` is the SEGS of the faces that `BBOX Detector (SEGS)` finds with `face_yolov8m.pt`. `input2` is the SEGS of the people that `SEGM Detector (SEGS)` finds with `person_yolov8m-seg.pt`.
* `select` 2 passes on the people, and the bar stands after `input2`. `SEGSPreview` shows each of them in its crop, with the rest of the crop faded.
* The example image is [sam-two-people.png](../images/sam-two-people.png).

### When the switch returns None

`Switch (Any)` returns `None` when `select` names an input without a link, and passes on a `None` that the selected input gives. A node that takes the `None` usually fails. The page then marks where the `None` came from.

* The mark is an orange frame and a bubble above the node, with the reason. It shows only with the **Modern Node Design (Nodes 2.0)** setting on.
* The page marks the switch when the node that fails takes the output of the switch directly.
* `select` names an input without a link: the switch is marked, for example with `returned None: select is 3, input3 has no link`.
* The selected input gave `None`: the switch is marked with `passed on the None of input1`, and the node that gave it with `gave None to the Switch (Any)`.
* The button on a bubble removes that mark. The next **Run** removes all marks.
* Only `Switch (Any)` is marked, not `Switch (latent/legacy)` or `Switch (SEGS/legacy)`.
* The server log also names the switch, the `select` and the reason.
* To use the `None` on purpose, test it with `ImpactIfNone`. A run that does not fail shows no mark.

[![The page marks a Switch (Any) that returned None](../workflow/logic-switch-none.png)](../workflow/logic-switch-none.png)

* `ImpactInt` gives `select` 3, but only `input1` and `input2` have a link. The workflow was saved with that 3. Since V9.5 an `ImpactInt` on `select` no longer takes a typed 3 here: to build this by hand, link the core `Int` node.
* The switch returns `None`, and `Invert Image Colors` fails on it. The page marks the switch with the reason.
* The fainter bar after `input3` shows that the run took `input3`, the input without a link.
* Turn the Nodes 2.0 setting on before you run the picture.

### Switch (images, mask)

`Switch (images, mask)` (`ImageMaskSwitch`) passes on one of four pairs of an image and a mask.

* `select` from 1 to 4 picks the pair.
* `images1` needs a link. The other images and all masks are optional, and one without a link gives `None` when its pair is selected.
* Every linked input runs, also the inputs of the pairs that the node does not pass on. `Switch (Any)` in `select_on_execution` mode runs only the input it passes on.

[![Switch (images, mask) passes on the second pair](../workflow/logic-image-mask-switch.png)](../workflow/logic-image-mask-switch.png)

* The first pair is a red picture and an all-white mask. The second pair is a blue picture and a mask with a white square in the middle.
* `select` 2 passes on the blue picture at `IMAGE` and the square at `MASK`.


## Nodes that change the page or the queue

Each click on **Run** queues one prompt, a copy of the workflow as it is at that moment. The nodes of this section work through the ComfyUI page in the browser. When one of them runs, the server sends a message to the page, and the page sets a widget, mutes a node or queues the workflow again. Their outputs do not show it.

* A prompt does not change after it is queued. A widget or a mute state that one of these nodes changes counts from the next prompt on. `Remote Boolean (on prompt)` and `Remote Int (on prompt)` are the exception, because they change the prompt as it is queued.
* `ImpactValueSender`, `Control Bridge`, `Set Widget Value`, `Set Mute State` and the queue triggers are output nodes. They run even when nothing is linked to their output. Like every node, they run again only when one of their inputs changed. In a prompt where nothing changed for them, they do nothing.
* Every browser tab that has ComfyUI open on the server gets the messages. Each tab acts on the workflow that it shows at that moment. With a second tab open, a queue trigger queues a prompt from each tab. Keep one tab open, and keep the workflow open while it repeats.
* A `node_id` is the ID number of the target node. To show the IDs on the canvas, set **Node ID badge mode** in the **Lite Graph** settings to `Show all`.

### ImpactValueSender and ImpactValueReceiver

`ImpactValueSender` sends `value` to every `ImpactValueReceiver` with the same `link_id`.

* When the sender runs, the page writes `value` into the `value` widget of each such receiver, and sets its `typ` to the type of the value.
* The receiver returns what its widget held when the prompt was queued. In the prompt that sends the value, it still returns the old one. Use the pair to carry a value from one prompt to the next, with a `Queue Trigger` behind the sender.
* `typ` converts the text of the widget. `INT` and `FLOAT` read a number, `BOOLEAN` is true only for the text `true` in any case, and `STRING` keeps the text.
* Send numbers, texts and booleans. The receiver has no `typ` for other values.
* The sender returns its `signal_opt` input as `signal`. Link `signal` to the node that must run after the sender, such as the `signal` of a `Queue Trigger`.

[![ImpactValueSender, ImpactValueReceiver and Queue Trigger count from 0 to 3](../workflow/logic-value-loop.png)](../workflow/logic-value-loop.png)

* The receiver starts at 0. `String Selector` takes the line under that number from `1 2 3 3`, which is the next number, and `ImpactConvertDataType` turns the text into an `INT`.
* The sender sends that number to the receiver, and the `Queue Trigger` behind it queues the workflow again. The next prompt starts with the new number.
* One click on **Run** gives five prompts, in which the receiver gives 0, 1, 2, 3 and 3. The fourth prompt sends 3 again, so nothing changed for the fifth prompt. Its nodes do not run, the trigger queues nothing, and the loop ends.
* The picture shows the page after the loop: the receiver holds 3.

### Sending images and latents

`Image Sender` (`ImageSender`) sends its images to every `Image Receiver` (`ImageReceiver`) with the same `link_id`. `LatentSender` does the same for a latent and `LatentReceiver`. Use them to carry a result into the next prompt, or to run a long workflow in two parts.

* `Image Sender` shows its images like `Preview Image`, and passes them on at `images`.
* When the sender runs, the page sets the `image` of each receiver to the sent picture, and shows it on the receiver. Like `ImpactValueReceiver`, the receiver gives the new picture from the next prompt on.
* The sent picture is a file in the temp folder of ComfyUI. With `save_to_workflow` on, the page also writes the picture into `image_data`, so that the workflow keeps it after the file is gone.
* `Image Receiver` also returns the alpha channel of the picture as `MASK`, as `Load Image` does.
* A receiver runs again only when its picture changed. With `trigger_always` on, it runs in every prompt.
* `LatentSender` saves the latent as a `.latent.png` file in the temp folder: a small preview with the latent inside. It has no output.
* `preview_method` sets how the preview is drawn. A method that does not fit the latent draws the one that fits, or only the label when none or several fit, and says so in the log. `None` draws only the label.
* `LatentReceiver` loads the sent latent. Its `latent` list also shows the `.latent` and `.latent.png` files of the input folder.

The examples are on [Image Sender, Image Receiver, Latent Sender, Latent Receiver](sender_receiver.md), with two older videos of these nodes:

* [Image Sender](sender_receiver.md#image-sender): a candidate picked from a batch of four is sent, and the next run enlarges it.
* [Image Receiver](sender_receiver.md#image-receiver): a loop in which each run enlarges the picture of the last run by 1.5.
* [Latent Sender and Latent Receiver](sender_receiver.md#latent-sender-and-latent-receiver): a second pass on the latent of the last run.

### Control Bridge

`Control Bridge` (`ImpactControlBridge`) passes `value` on, or keeps the nodes behind it from running. `mode` is `Active` or `Stop/Mute/Bypass`, and `behavior` says how the bridge stops them.

* `Stop`: with `mode` at `Active`, the value goes on. With `Stop/Mute/Bypass`, the nodes that take the output, and the nodes after them, do not run in this prompt. The nodes that give the bridge its `value` do not run either, unless another node needs them. The page does not change.
* `Mute` or `Bypass`: with `mode` at `Stop/Mute/Bypass`, the bridge mutes or bypasses the nodes linked to its output. With `Active`, it makes them active again. The bridge looks through reroute nodes to the nodes behind them. Nodes further on keep their mode.
* The bridge works inside a subgraph. When its output leaves the subgraph, it acts on the nodes behind the subgraph node.
* When one of those nodes is not in that mode yet, the bridge interrupts the prompt that runs. The page then changes the mode of the nodes and queues the workflow again, so one click on **Run** gives two prompts. When all of them are in that mode already, the bridge passes its value on.
* `Mute` and `Bypass` read the workflow that the page sends with the prompt. A prompt sent to the API without it gets the value passed on and a warning in the log.
* The bridge does not work correctly with a batch count above 1. It is not guaranteed to work when a seed is randomized before it, or when `Queue Trigger`, `Set Widget Value` or `Set Mute State` change the workflow before it. Place those nodes at the end of the workflow. To change a seed for each prompt, set it with `Set Widget Value` at the end.

[![Control Bridge with each behavior](../workflow/logic-control-bridge.png)](../workflow/logic-control-bridge.png)

* Four bridges get the number 37. The first is `Active`, the other three are at `Stop/Mute/Bypass` with the behaviors `Stop`, `Mute` and `Bypass`.
* One click on **Run** gave three prompts. The `Mute` bridge and the `Bypass` bridge each interrupted one, and the page queued the workflow again after each.
* After the run, the preview behind the active bridge shows 37. The preview behind `Stop` stays empty. The preview behind `Mute` is muted, and the one behind `Bypass` is bypassed.
* To run the nodes behind them again, set those bridges to `Active` and click **Run**.

### Set Widget Value and Set Mute State

`Set Widget Value` (`ImpactSetWidgetValue`) sets a widget of another node. `Set Mute State` (`ImpactNodeSetMuteState`) mutes another node or makes it active.

* `node_id` names the target node, and `widget_name` names its widget, such as `seed`.
* `Set Widget Value` sets the value of the input that has a link: `boolean_value`, `int_value`, `float_value` or `string_value`. With several links, the first in that order wins. With none, the node does nothing.
* The page does not check the type or the range. Give a value of the widget's type, inside its range.
* `Set Mute State` with `set_state` at `mute` mutes the target, and with `active` makes it active. It cannot bypass a node.
* Both return their `signal` input as `signal_opt`. Lead `signal` from the node that must run before them.

[![Set Widget Value, Remote Int, Remote Boolean, Set Mute State and ImpactLogger after one run](../workflow/logic-set-widget.png)](../workflow/logic-set-widget.png)

* The node IDs show in the badges above the nodes. Each node in the second column names its target by that ID.
* `Set Widget Value` set node 7 from 1 to the linked 37. In this prompt, node 7 still gave 1.
* `Remote Int (on prompt)` set node 8 to 77, and `Remote Boolean (on prompt)` set node 9 to true, before the prompt ran. Both gave the new value in this prompt.
* `Set Mute State` muted node 10 after it ran in this prompt. In the next prompt it does not run.
* `ImpactLogger` shows the 37 it got in its text box.
* The canvas in the picture shows the page after one run. The workflow saved in the picture is the one from before that run: load it and click **Run** to see the values change.

### Remote Boolean (on prompt) and Remote Int (on prompt)

`Remote Boolean (on prompt)` (`ImpactRemoteBoolean`) and `Remote Int (on prompt)` (`ImpactRemoteInt`) set a widget of another node when the server receives the prompt, before any node runs.

* The server writes `value` into the widget `widget_name` of the node `node_id` in the prompt, and the page shows the new value in that widget. The prompt that you queued already uses it.
* They act on every prompt, also when nothing about them changed.
* `Remote Boolean (on prompt)` sets only a boolean widget. `Remote Int (on prompt)` sets an integer or a float widget.
* `Remote Int (on prompt)` also writes its number into a boolean widget. The toggle then holds a number, and 5 gave true. Use `Remote Boolean (on prompt)` for a toggle.
* The node does nothing when the target is not in the prompt, for example because it is muted. It also does nothing when the target has no widget of that name, when that widget has a link, or when the widget holds a type that the node does not set.
* They act before the other prompt handlers of the pack. A `Remote Int (on prompt)` can therefore set the `select` of a switch in `select_on_prompt` mode.

[![Remote Int sets the select of a switch, Remote Boolean the cond of a branch](../workflow/logic-remote.png)](../workflow/logic-remote.png)

* The node IDs show in the badges above the nodes. `Remote Int (on prompt)` names node 7, the `Switch (Any)`, and its widget `select`. `Remote Boolean (on prompt)` names node 8, the `ImpactConditionalBranch`, and its widget `cond`.
* Before the run, `select` was 1 and `cond` was false. The server set them to 2 and true when it received the prompt, and the page shows the new values. The bar of the switch moved with `select` and stands after `input2`.
* The same prompt already used them: the switch gave `a green apple`, and the branch gave `on a wooden table`.
* The workflow saved in the picture holds `select` 1 and `cond` false, as before the run.

[![Run sets select to 2 and cond to true before any node runs](../video/logic-remote.gif)](../video/logic-remote.mp4)

* The video shows the same workflow at **Run**: `select` goes from 1 to 2 and `cond` from false to true, and the two previews show what that run gave. Click the picture for the video file.

### Queue Trigger and Queue Trigger (Countdown)

`Queue Trigger` (`ImpactQueueTrigger`) queues the workflow again each time it runs with `mode` at `Trigger`.

* The page queues the workflow as it is at that moment, with the widgets that other nodes changed.
* Like every node, it runs only when its `mode` or a node before its `signal` changed since its last run. When nothing changed, the prompt it queued last runs without it, and the loop ends there. A `signal` that changes in every prompt loops until you set `mode` to `Don't trigger`.
* The page queues the next prompt as soon as the message arrives. A node that must act first, such as an `ImpactValueSender`, has to run before the trigger. Lead the trigger's `signal` through that node.
* Keep the batch count at 1. With more, the prompts are built before the values change, and a loop does not work.
* `signal_opt` returns `signal`.

[![Queue Trigger repeats the workflow while n is below 3](../workflow/logic-queue-trigger.png)](../workflow/logic-queue-trigger.png)

* `n` is a core `Int` node with **control after generate** at `increment`. The page adds 1 to it each time it queues the workflow.
* The `signal` of the trigger comes from the preview of `n`, so it changes in every prompt. `ImpactCompare` tests `n < 3` and sets the `mode` of the trigger.
* One click on **Run** gave four prompts, with `n` 0, 1, 2 and 3. In the fourth, `n < 3` was false, so the trigger queued nothing and the loop ended.
* The picture shows the page after the last prompt. The widget of `n` shows 4, because the page added 1 when it queued that prompt. Set it back to 0 before the next click.

`Queue Trigger (Countdown)` (`ImpactQueueTriggerCountdown`) repeats the workflow a set number of times.

* `count` is the number of this prompt, from 0. `total` is the number of prompts.
* With `mode` at `Trigger` and `count` below `total` minus 1, the node sets its own `count` widget to `count` plus 1 and queues the workflow again. At `total` minus 1, it sets `count` back to 0 and queues nothing. One click on **Run** with `count` at 0 therefore gives `total` prompts.
* The outputs `count` and `total` give other nodes the number of the prompt, for example for the `select` of a `String Selector`.
* `signal` is optional and comes out as `signal_opt`.
* The node queues the next prompt as soon as it runs, before the nodes that take its `count`. A value that this prompt computes later is not in the next prompt. For that, use `Queue Trigger` behind the node that must run first.

[![Queue Trigger (Countdown) runs the workflow three times](../workflow/logic-countdown.png)](../workflow/logic-countdown.png)

* `count` is 0 and `total` 3. `String Selector` picks the line with the number `count`.
* One click on **Run** gave three prompts, with `count` 0, 1 and 2. They picked `a red apple`, `a green apple` and `a yellow apple`.
* The picture shows the page after the last prompt: the previews show its `count` 2 and its line, and the `count` widget is back at 0 for the next click.

To repeat a workflow until a condition is true, use `ImpactConditionalStopIteration` with **Run (Instant)**. See [Conditional Stop Iteration](stop_iteration.md).

### Execution Order Controller and Sleep

* `Execution Order Controller` (`ImpactExecutionOrderController`) passes `signal` and `value` on unchanged. A node that takes its `value` output runs only after the node that gives its `signal`. Link the output of the node that must run first to `signal`, and lead the input of the node that must run later through `value`.
* `Sleep` (`ImpactSleep`) waits `seconds` and then returns `signal` as `signal_opt`. The server runs no other node during the wait.

[![Execution Order Controller passes the second text on after the Sleep](../workflow/logic-execution-order.png)](../workflow/logic-execution-order.png)

* The first preview runs first. Its output goes to `Sleep`, which waits 2 seconds and passes it on to the `signal` of the `Execution Order Controller`.
* The second text goes through `value`. The preview behind it runs only after the `Sleep`, 2 seconds after the first preview.


## Info and debug nodes

### ImpactImageInfo and ImpactLatentInfo

* `ImpactImageInfo` returns the number of images in the batch as `batch`, the size in pixels as `height` and `width`, and the number of channels as `channel`.
* `ImpactLatentInfo` returns the same for a latent. `height` and `width` are the size of the latent times 8, and `channel` is the number of latent channels. For a video latent, which has a frame axis, `height` gives the number of frames times 8, and `width` the height of the latent times 8.

[![ImpactImageInfo with the size of a picture](../workflow/logic-image-info.png)](../workflow/logic-image-info.png)

* The picture is one image of 1024 x 576 pixels with three color channels.
* The example image is [sam-two-people.png](../images/sam-two-people.png).

[![ImpactLatentInfo with the size of four empty latents](../workflow/logic-latent-info.png)](../workflow/logic-latent-info.png)

* `Empty Latent Image` makes four latents for a picture of 512 x 768. Each latent is 64 x 96 with 4 channels.
* `ImpactLatentInfo` gives the `batch` 4, the `height` 768, the `width` 512 and the `channel` 4.

### ImpactLogger

* `ImpactLogger` writes `data` and the whole prompt to the console of the server. It also shows `data` as text in its `text` widget, in place of what the widget held.

[![ImpactLogger shows the text that String Selector picked](../workflow/logic-logger.png)](../workflow/logic-logger.png)

* `String Selector` picks `a yellow apple`. `ImpactLogger` shows it in its text box and writes it to the console, with the prompt.

### ImpactDummyInput

* `ImpactDummyInput` returns the text `DUMMY`. Link it to the `model` of a detailer, such as `Detailer (SEGS)` or `FaceDetailer`, or to the `model` of the `BASIC_PIPE` or `DETAILER_PIPE` that a pipe detailer takes. The detailer then skips the sampling and pastes every crop back unchanged.
* Use it to try the detection settings of a detailer without waiting for the sampling.

[![FaceDetailer with ImpactDummyInput finds the faces and samples nothing](../workflow/logic-dummy-input.png)](../workflow/logic-dummy-input.png)

* `ImpactDummyInput` stands in for `model`, `clip`, `vae`, `positive` and `negative`. `FaceDetailer` does not use them when it skips the sampling, so the picture loads no checkpoint.
* `FaceDetailer` finds the two faces with `face_yolov8m.pt`. `cropped_refined` shows the two crops as they are, at `bbox_crop_factor` 3.0: the areas that the detailer would redraw.
* `image` looks the same as the input picture.
* The example image is [sam-two-people.png](../images/sam-two-people.png).
