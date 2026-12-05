# Interactive SAM + PreviewBridge

* By utilizing Interactive SAM Detector and PreviewBridge node together, you can perform inpainting much more easily. You click a few points on an object in the picture of a `Preview Bridge`, SAM makes the mask of that object, and the nodes after the bridge change only what the mask covers.

[![Preview Bridge with a mask from the SAM Detector](../images/interactive-sam-workflow.png)](../images/interactive-sam-workflow.png)

* `Preview Bridge (Image)` shows the picture of `Load Image` and passes it on with the mask saved on it. Its preview shows the masked area see-through, here over the green of the node: the shirt of the man, from the points in the picture below.
* `MASK to SEGS` makes one SEG of the `MASK` of the bridge. `Detailer (SEGS)` repaints it with the prompt `a grey knitted wool sweater`, with the inpainting model `SD1.5/epicrealism_v10-inpainting.safetensors`, `inpaint_model` on and `denoise` 1.0. Only the shirt changes. See [Detailers](detailers.md).
* The mask is saved on the node, not in the workflow. A workflow loaded from the picture has no mask on its `Preview Bridge` until you make one as below.
* The example image is [sam-two-people.png](../images/sam-two-people.png).

[![The whole way in one video: Run, Open in SAM Detector, points, Detect, Save to node, Run](../video/interactive-sam.gif)](../video/interactive-sam.mp4)

* The video shows the steps of the next section on this workflow: two points on the shirt, three points to leave out, `Detect`, `Save to node`, and a second **Run** that repaints only the shirt. Click the picture for the video file.


## Making a mask with the SAM Detector

1. Run the workflow once. A `Preview Bridge` shows its picture only after it ran. Before that, the SAM Detector shows a notice in place of opening.
2. Right-click the `Preview Bridge` and choose `Open in SAM Detector`.

   [![The menu of Preview Bridge with Open in SAM Detector](../images/SAMDetector-menu.png)](../images/SAMDetector-menu.png)

3. Left-click a point on the object: it is a point to include, drawn in blue. Right-click a point to leave out, drawn in red. Press `Detect`, and the mask that SAM returns covers the picture in white.

   [![Two points on the shirt, three to leave out, and the mask that SAM returns](../images/interactive-sam-select.png)](../images/interactive-sam-select.png)

   * Above, two blue points are on the shirt of the man, and red points on his face and on his arms below the sleeves. SAM returns the shirt. With blue points on the shirt alone, it returned the whole man.
   * `Undo` takes the last point back. `Clear` removes the points and the mask.
   * `Confidence` (70 at first): SAM proposes several masks for the points, each with a score. The SAM Detector joins the masks that score at least `Confidence` / 100; when none does, it takes the best one. A higher value keeps fewer of them, and the mask gets smaller. A SAM3 model returns one mask without a score, and `Confidence` does not apply to it.
4. Press `Save to node`. The mask goes into the picture of the node, and `Preview Bridge` returns it as `MASK`. Run the workflow again.

   [![Preview Bridge with the saved mask, and the mask it returns](../images/SAMDetector-result.jpg)](../images/SAMDetector-result.jpg)

* `Open in SAM Detector` is in the menu of every node with an `IMAGE` or `MASK` output that shows a picture, such as `Load Image`. On `Load Image`, `Save to node` writes the mask into the alpha of its picture, and `Load Image` returns it as `MASK`.
* From the Clipspace: choose `Copy (Clipspace)` in the menu of a node, open the Clipspace, and press `Impact SAM Detector`. There the button reads `Save`: the mask goes to the Clipspace, and `Paste (Clipspace)` in the menu of a node puts it there.

## The model of the SAM Detector

Since V9.5 the SAM Detector takes SAM, SAM2 and SAM3 models. Before, it took SAM models only.

[![Settings > Impact Pack > SAM Detector](../images/sam-detector-settings.png)](../images/sam-detector-settings.png)

* `Settings` > `Impact Pack` > `SAM Detector` chooses the model:
  * `SAM kind`: `SAM`, `SAM2` or `SAM3`.
  * `SAM model`: a model of that kind. The list holds the files of that kind that `SAMLoader (Impact)` lists, and a SAM2 file only under a name that `SAMLoader (Impact)` knows.
  * `Device`: `ComfyUI's device` or `CPU`, for a SAM or SAM2 model. A SAM3 model runs on ComfyUI's device.
* `SAM kind` and `Device` start at `impact-pack.ini`. With that value, the SAM Detector uses `sam_editor_model` and `sam_editor_cpu` of the file `impact-pack.ini` in the Impact Pack folder, and `SAM model` shows that model. `sam_editor_model` is `sam_vit_b_01ec64.pth` by default.
* When the model cannot be used, the page opens a download and install guide in place of the SAM Detector. It says why: the file is not in the model folders, there is no model of the kind, the `sam2` package is missing, or ComfyUI cannot run SAM3.
* The SAM Detector keeps its model apart from the models of a workflow, so it uses that much more memory. When it has to load the model while a workflow runs, it asks first: `Load the model` or `Don't load now`.
* For the files of each kind, see [SAM, SAM2 and SAM3 models](detectors.md#sam-sam2-and-sam3-models).
