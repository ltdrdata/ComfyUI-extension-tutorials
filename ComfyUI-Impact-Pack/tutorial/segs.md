# Working with SEGS

A detector returns what it found as `SEGS`. A `SEGS` holds one SEG for each area, with its mask, bbox, crop region, label and confidence, as [Detectors](detectors.md) explains. The nodes on this page sit between the detector and the Detailer. They show SEGS, choose the SEGs to refine, combine and change SEGS, and give them a ControlNet or an IPAdapter.

To make SEGS from a mask, see [MASK to SEGS](detectors.md#mask-to-segs). To make them from the bounding boxes of ComfyUI, see [Bounding Boxes to SEGS](detectors.md#bounding-boxes-to-segs).


## Look at SEGS

### SEGSPreview

`SEGSPreview` shows a picture of each SEG.

* The picture is the image that the SEG carries. See [The image a SEG carries](#the-image-a-seg-carries).
* A SEG without an image shows the crop of `fallback_image_opt`. When `fallback_image_opt` is not connected either, the node shows nothing for that SEG.
* When the first SEG has no image and `fallback_image_opt` is not connected, the node shows nothing at all, even for the SEGs after it that have an image.
* With `alpha_mode` enabled, the area outside the mask is see-through. `min_alpha` sets how much of that area stays visible, from 0 for nothing to 1 for all of it.
* The `IMAGE` output is a list with the picture of each SEG. With `alpha_mode`, the pictures are black outside the mask.

[![SEGSPreview with alpha_mode disabled and enabled](../workflow/segs-preview.png)](../workflow/segs-preview.png)

* `SEGM Detector (SEGS)` with `segm/person_yolov8m-seg.pt` finds the two people in [sam-two-people.png](../images/sam-two-people.png). The mask of each SEG has the shape of the person, and `crop_factor` 1.2 makes the crop region a little larger than the person.
* With `alpha_mode` disabled, `SEGSPreview` shows the crop region of each SEG as it is.
* With `alpha_mode` enabled and `min_alpha` 0.2, the part outside the mask is almost see-through, so the shape of the mask shows.

### Count Elts in SEGS

* `Count Elts in SEGS` (`ImpactCount_Elts_in_SEGS`) returns the number of SEGs as an `INT`. Show it with `Preview as Text`, or give it to a node that takes a number.
* A SEG that holds the masks of many video frames counts once.
* To check only whether a SEGS has any SEG, `SEGS isn't Empty` returns a `BOOLEAN`.

[![Count Elts in SEGS picks a prompt for each face](../workflow/segs-count.png)](../workflow/segs-count.png)

* `BBOX Detector (SEGS)` finds the two faces in [sam-two-people.png](../images/sam-two-people.png), and `Count Elts in SEGS` returns 2.
* The number goes to `select` of `String Selector`, whose lines hold a wildcard for no face, for one face and for two faces. Line 2 gives each face its own prompt with `[ASC]` and `[SEP]`, from left to right (see [Special syntax for Detailer wildcard](ImpactWildcard.md#special-syntax-for-detailer-wildcard)).
* `Detailer (SEGS/pipe)` with `SD1.5/epicrealism_naturalSinRC1VAE.safetensors` and `denoise` 0.45 takes that line as its `wildcard`: the man gets a full beard, the woman red lipstick. A picture with one face would get line 1.

### SEGS to masks

Three nodes turn SEGS into masks of the size of the image. The mask of each SEG is placed at its crop region, and the rest is empty.

* `SEGS to MASK (combined)` (`SegsToCombinedMask`) returns one mask that holds the masks of all SEGs.
* `SEGS to Mask List` (`ImpactSEGSToMaskList`) returns a list with a mask for each SEG. The node after it runs once for each mask.
* `SEGS to Mask Batch` (`ImpactSEGSToMaskBatch`) returns the same masks as one batch.
* A SEG that holds the masks of video frames gives a mask for each frame in the list and in the batch.
* A SEGS without SEGs gives one empty mask in the list and in the batch.

[![SEGS to MASK (combined), SEGS to Mask List and SEGS to Mask Batch](../workflow/segs-to-masks.png)](../workflow/segs-to-masks.png)

* `SEGM Detector (SEGS)` finds the two people in [sam-two-people.png](../images/sam-two-people.png), each with the shape of the person as the mask.
* `Blur Image` blurs the whole photo. `Image Composite Masked` puts the photo over the blurred copy through the mask of `SEGS to MASK (combined)`: the two people stay sharp in front of a blurred park.
* `SEGS to Mask List` gives a mask for each person, each as large as the picture. `Image Composite Masked` runs once for each mask and puts that person on a white `Empty Image`.
* `SEGS to Mask Batch` gives the same two masks as one batch. `Invert Mask` and `Join Image with Alpha` take the whole batch in one run and cut both people out of the photo, with a see-through background.

### SEGS to bounding boxes

`SEGS to Bounding Boxes` (`ImpactSEGSToBoundingBoxes`, V9.3 or later) returns the bbox of each SEG as the `BOUNDING_BOX` that nodes of ComfyUI take, such as `SAM3 Detect`, `Draw BBoxes` and `Crop By Bounding Boxes`.

* The output is a list of boxes for each frame. A box has `x`, `y`, `width` and `height`, the label of the SEG as `label` and its confidence as `score`.
* The SEGS of an image give one list. A node of ComfyUI that gets one list with a batch of images uses it for every image.
* A SEGS without SEGs gives one list without a box.
* The node takes any SEGS, so the nodes of [Choose SEGs](#choose-segs) work before it.

In the workflow below, `BBOX Detector (SEGS)` finds two faces. `SAM3 Detect` of ComfyUI makes a mask inside each box, and `Draw BBoxes` draws the boxes.

[![SEGS to Bounding Boxes](../workflow/segs-to-bounding-boxes.png)](../workflow/segs-to-bounding-boxes.png)

* `SAM3 Detect` segments inside the boxes only when its `conditioning` is not connected. With a text, it takes the boxes as examples of what the text names.
* `Load Checkpoint` loads the SAM3 model for `SAM3 Detect`. It is the file that `SAMLoader (Impact)` loads, see [SAM, SAM2 and SAM3 models](detectors.md#sam-sam2-and-sam3-models).
* `Crop Image` of ComfyUI takes a single box, not this list.
* For the other direction, see [Bounding Boxes to SEGS](detectors.md#bounding-boxes-to-segs).

#### The boxes of a video

When a SEG holds a mask for each frame of a video, every frame gets a list of its own. The box of a SEG in a frame is the box around its mask in that frame, and a frame without a mask of the SEG gets no box for it.

* `SAM2 Video Detector (SEGS)`, `SAM3 Video Detector (SEGS)` and `MASK to SEGS for Video` give such SEGS. So does `Simple Detector for Video (SEGS)` with `masking_mode` set to `Combine neighboring frames` or `Don't combine`.
* `Simple Detector for Video (SEGS)` with `Pivot SEGS` gives SEGs with one mask for all frames. Their boxes are one list, with the box around the object in all frames, and a node of ComfyUI uses that list for every frame.

In the workflow below, `SAM3 Video Detector (SEGS)` tracks two faces through the 25 frames of [sam-video-example.mp4](../images/sam-video-example.mp4). `Draw BBoxes` draws the box of each face in every frame, and `Crop By Bounding Boxes` crops every frame to the faces.

[![SEGS to Bounding Boxes with a video](../workflow/segs-to-bounding-boxes-video.png)](../workflow/segs-to-bounding-boxes-video.png)

* `Crop By Bounding Boxes` makes one crop for each frame, around all boxes of that frame.

To follow one object, choose its SEG first. In the workflow below, `SEGS Filter (ordered)` with `target` `x1`, `order` `ascending` and `take_count` 1 keeps the left face, and `Crop By Bounding Boxes` follows that face through the 25 frames.

[![SEGS to Bounding Boxes after SEGS Filter (ordered)](../workflow/segs-to-bounding-boxes-video-one-face.png)](../workflow/segs-to-bounding-boxes-video-one-face.png)

### SEGSToImageList

* `SEGSToImageList` returns a list with the picture of each SEG, for nodes that take images.
* The picture is the image that the SEG carries, or else the crop of `fallback_image_opt`. With neither, it is a black image of 64 x 64. The mask is not applied.
* A SEGS without SEGs gives one black image of 64 x 64.

[![SEGSToImageList gives each person as a picture of its own](../workflow/segs-to-image-list.png)](../workflow/segs-to-image-list.png)

* `SEGM Detector (SEGS)` with `crop_factor` 1.2 finds the two people in [sam-two-people.png](../images/sam-two-people.png).
* `SEGSToImageList` gives the crop region of each person as a picture of its own. The mask of the person is not applied, so the park around each person stays in the picture.
* `Upscale Image (using Model)` with `RealESRGAN_x2.pth` runs once for each picture of the list and makes it twice as large. `Save Image` saves the two people as two files.

### The coordinates of a SEG

* `From SEG_ELT bbox` (`ImpactFrom_SEG_ELT_bbox`) and `From SEG_ELT crop_region` (`ImpactFrom_SEG_ELT_crop_region`) return `left`, `top`, `right` and `bottom` as `INT` values.
* Connect the `bbox` or the `crop_region` output of `From SEG_ELT` to them. `Decompose (SEGS)` gives `From SEG_ELT` one element for each SEG, so the two nodes return a value for each SEG. [Single SEGs](#single-segs) explains these nodes.
* The crop region is the area that a Detailer cuts out and refines. The bbox is the box of the detection inside it.

[![From SEG_ELT bbox and From SEG_ELT crop_region blur one face of the photo](../workflow/segs-coordinates.png)](../workflow/segs-coordinates.png)

* `BBOX Detector (SEGS)` with `crop_factor` 2 finds the two faces in [sam-two-people.png](../images/sam-two-people.png). `SEGS Filter (ordered)` with `target` `x1`, `descending` and `take_count` 1 keeps the face on the right, the woman's.
* `Blur Image` blurs the `cropped_image` of her SEG, the crop of her crop region. Its `blur_radius` comes from `From SEG_ELT bbox`: `Math Expression` takes a quarter of `right` minus `left`, so a larger face gets a stronger blur.
* `Image Composite Masked` pastes the blurred crop back into the photo at `left` and `top` of `From SEG_ELT crop_region`, through the `cropped_mask` of the SEG. Her face is blurred where it was, and the rest of the photo stays as it is.


## Choose SEGs

The filters return the SEGs they keep as `filtered_SEGS`. The ordered, range and label filters also return the other SEGs as `remained_SEGS`, so that a second Detailer can refine them with other settings.

### By size and place

`SEGS Filter (ordered)` and `SEGS Filter (range)` measure the crop region of a SEG, not its bbox. A larger `crop_factor` at the detector gives larger values.

`SEGS Filter (ordered)` (`ImpactSEGSOrderedFilter`) sorts the SEGs and takes some of them.

* `target` is the value to sort by. `area(=w*h)`, `width` and `height` are the size of the crop region. `x1`, `y1`, `x2` and `y2` are its left, top, right and bottom edges. `confidence` is the score of the detector. `none` keeps the order of the SEGS.
* `descending` puts the largest value first, and `ascending` the smallest.
* `take_start` is the place of the first SEG to take, counted from 0. `take_count` is the number of SEGs to take.
* For example, `area(=w*h)`, `descending`, `take_start` 0 and `take_count` 1 keep the largest face.

`SEGS Filter (range)` (`ImpactSEGSRangeFilter`) keeps the SEGs whose value lies in a range.

* `target` has the values of the ordered filter and two more. `length_percent` is the longer side of the crop region divided by the shorter side, times 100. A square gives 100. `confidence(0-100)` is the score of the detector times 100.
* `inside` keeps the SEGs from `min_value` to `max_value`. `outside` keeps the SEGs below `min_value` or above `max_value`.
* `min_value` and `max_value` are whole numbers.

[![SEGS Filter (range) keeps the faces whose crop region is 150 pixels wide or wider](../workflow/segs-filter-range.png)](../workflow/segs-filter-range.png)

* `BBOX Detector (SEGS)` with `crop_factor` 3 finds three faces in [combination-original.png](../images/combination-original.png).
* `SEGS Filter (range)` with `target` `width`, `inside` and `min_value` 150 keeps the two women in front. Its `remained_SEGS` hold the face of the man far behind. His crop region is 53 pixels wide.
* `DetailerDebug (SEGS/pipe)` with `SD1.5/dreamshaper_7.safetensors`, `denoise` 0.5 and the wildcard `(smiling:1.2), detailed face` refines only the `filtered_SEGS`. Its crops before and after show the two women, who now smile. The man far behind stays as he was: a face a few pixels wide gains nothing from a redraw.

The ordered, range and label filters also exist as hooks for `FaceDetailer` and the detectors. See [Choose which detections to refine](detailer_hooks.md#choose-which-detections-to-refine).

In the crowd workflow below, `SEGS Filter (ordered)` gives the largest face to one Detailer and its `remained_SEGS` to a second Detailer with other settings.

[![The largest face and the other faces refined with other settings](../workflow/crowd-face.png)](../workflow/crowd-face.png)

* `KSampler` makes a woman walking toward the camera on a crowded city street, with the SDXL checkpoint `SDXL/juggernautXL_juggernautX.safetensors` at 1024x768 and 30 steps.
* `BBOX Detector (SEGS)` with `threshold` 0.4 finds the faces. Its `drop_size` 40 keeps only the faces whose box is more than 40 pixels wide and high. A redraw turned the smaller, blurred faces far behind into other people.
* The first `DetailerDebug (SEGS)` refines the largest face with `guide_size` 1024, 30 steps, `dpmpp_2m`, `denoise` 0.3 and the wildcard `photograph of a woman in her mid twenties with (red lipstick:1.3), gray-blue eyes, soft features, ...`. Its own negative holds `makeup, eyeshadow, eyeliner, teenager, girl, child`. She now wears red lipstick and stays the same woman.
  * A low `denoise` keeps the face. A larger change, such as sunglasses at `denoise` 0.55 or a broad smile, redrew the whole face of the box and gave her another face.
* The second `DetailerDebug (SEGS)` refines the three other faces with `guide_size` 512 for the crop region, 20 steps, `denoise` 0.4 and the wildcard `photograph of a face, natural expression, detailed face`. Its `cropped` and `cropped_refined` outputs show them before and after: the same people, sharper.
* `Upscale Image By` only enlarges these crops for the previews. The two large previews show the picture before and after both Detailers.

### By label

`SEGS Filter (label)` (`ImpactSEGSLabelFilter`) keeps the SEGs with the labels you list.

* Write the labels in `labels`, separated by commas. `all` keeps every SEG.
* `eyes`, `eyebrows` and `pupils` also keep their `left_` and `right_` labels, such as `left_eye`.
* `preset` only helps to fill in `labels`. A choice in `preset` adds that label to the end of `labels`. The filter reads `labels` only.
* The labels come from the detector. The faces of `bbox/face_yolov8m.pt` have the label `face`. `MediaPipe FaceMesh to SEGS` gives the parts of a face labels such as `mouth` and `left_eye`. `SEGS Merge` gives `merged`, and `SEGS Assign (label)` sets labels of your own.
* The `labels` input of `BBOX Detector (SEGS)` and `SEGM Detector (SEGS)` runs this filter and keeps its `filtered_SEGS`.

[![SEGS Filter (label) keeps the long-sleeved shirt](../workflow/segs-filter-label.png)](../workflow/segs-filter-label.png)

* `SEGM Detector (SEGS)` with `segm/deepfashion2_yolov8s-seg.pt` finds the clothes in [sam-two-people.png](../images/sam-two-people.png) and labels them by kind: `long_sleeved_shirt` for the shirt of the man and `short_sleeved_shirt` for the top of the woman. `From SEG_ELT` and `String List to String` show the labels.
* `SEGS Filter (label)` with `long_sleeved_shirt` keeps the shirt of the man. Its `remained_SEGS` hold the top of the woman.
* The labels of this model are among the choices of `preset`.

The [detector labels workflow](../workflow/detector-labels.png) of [Detectors](detectors.md#bbox-detector-segs-and-segm-detector-segs) keeps only some labels with the `labels` input of `BBOX Detector (SEGS)`. To see the label of each SEG, take it out with `From SEG_ELT`, as in [Single SEGs](#single-segs).

`SEGS Classify` splits SEGs into `filtered_SEGS` and `remained_SEGS` by the scores of a Hugging Face image classifier.

### By overlap

When two detectors, or two runs of one detector, find the same area, the Detailer refines it twice. These two filters remove such SEGs. They compare the masks of the SEGs.

`SEGS Filter (intersection)` (`ImpactSEGSIntersectionFilter`) compares two SEGS.

* It removes a SEG of `segs1` when one SEG of `segs2` covers more than `ioa_threshold` of its mask. The share is the overlap divided by the mask area of the SEG of `segs1`.
* A lower `ioa_threshold` removes more SEGs.
* Its only output is what is left of `segs1`. `segs2` stays as it is, for its own Detailer or for `SEGS Concat`.

`SEGS Filter (non max suppression)` (`ImpactSEGSNMSFilter`) works inside one SEGS.

* It goes through the SEGs from the highest confidence down. It keeps a SEG and removes each other SEG that overlaps it by `iou_threshold` or more. The overlap is the shared area divided by the area of both masks together.
* A lower `iou_threshold` removes more SEGs.
* Use it after `SEGS Concat` has put the SEGS of two detectors together.

[![SEGS Filter (intersection) and SEGS Filter (non max suppression)](../workflow/segs-overlap.png)](../workflow/segs-overlap.png)

* Two `BBOX Detector (SEGS)` nodes, one with `bbox/face_yolov8m.pt` and one with `bbox/face_yolov8s.pt`, find the same two faces in [sam-two-people.png](../images/sam-two-people.png). All Detailers use `SD1.5/epicrealism_naturalSinRC1VAE.safetensors` at `denoise` 0.45.
* `SEGS Concat` puts their SEGs into one SEGS: 4 SEGs. `SEGS Filter (non max suppression)` leaves 2, one for each face. The Detailer after it has a prompt for each face, from left to right (`[ASC]` and `[SEP]`): the man gets a full beard and the woman red lipstick.
* The bottom preview is the same Detailer on all 4 SEGs. It refines each face twice, and the prompts take turns, so the second pass gives the man the prompt of the woman: he comes out as a woman with red lipstick.
* `SEGS Filter (ordered)` takes the left face of the first detector, and Detailer A gives it the beard. `SEGS Filter (intersection)` removes that face from the SEGs of the second detector, so Detailer B refines only the face that A has not refined, with the lipstick prompt.

### By hand

`Picker (SEGS)` (`ImpactSEGSPicker`) passes on the SEGs that you pick in a gallery.

1. Run the workflow once. The node keeps a picture of each SEG.
2. Click `pick`. The gallery shows the pictures, darker outside the mask.
3. Click a picture to select it or to clear it. Ctrl-click selects that picture alone.
4. Click **Done**. `picks` now holds the numbers of the selected pictures, such as `1, 3`.
5. Run the workflow again.

* `picks` counts from 1, in the order of the SEGS. You can also type the numbers. A number without a SEG is ignored.
* With an empty `picks`, the node returns a SEGS without SEGs.
* The pictures come from the image that each SEG carries, or else from `fallback_image_opt`.

In the Picker workflow below, `SEGSDetailer` with `batch_size` 4 makes four refined versions of a face, each with its own seed. `SEGSToImageList` shows them, and `Picker (SEGS)` gives the one in `picks` to `SEGSPaste`.

[![SEGSDetailer makes four candidates and Picker (SEGS) passes on the picked one](../workflow/segs-picker.png)](../workflow/segs-picker.png)

* `KSampler` makes a woman with long white hair on a city street at night, with `SD1.5/dreamshaper_7.safetensors`. `BBOX Detector (SEGS)` finds her face.
* The pipe of `SEGSDetailer` has its own prompt: a colorful tattoo on her face. With `batch_size` 4 and `denoise` 0.6 it refines the face four times, and each candidate gets another tattoo. The SEGs of the candidates follow each other in the SEGS, so `picks` counts them in that order.
* After the first run, `pick` opened the gallery below. A click on the second picture and **Done** wrote `2` into `picks`, and the second run pasted that candidate. The two previews at the right show the picture before and after `SEGSPaste`.

[![The gallery of Picker (SEGS) with the second picture selected](../workflow/segs-picker-gallery.png)](../workflow/segs-picker-gallery.png)

* A selected picture has a blue frame.
* The gallery lies over the canvas, which shows through it. **Cancel** closes it without changing `picks`.

### Example

[![Choose faces by size and give each its own Detailer](../workflow/segs-choose.png)](../workflow/segs-choose.png)

* The `BBOX Detector (SEGS)` looks for the faces of the three people in [combination-original.png](../images/combination-original.png), and `Count Elts in SEGS` shows that it found 3.
* `SEGS Filter (range)` keeps the SEGs whose crop region is 150 pixels wide or wider. It leaves out the small face far behind.
* `SEGS Filter (ordered)` takes the SEG with the largest crop region from them. Its `remained_SEGS` hold the other face in front.
* Detailer 1 makes the largest face smile, and Detailer 2, on the picture of Detailer 1, gives the other face sunglasses. Both use `SD1.5/dreamshaper_7.safetensors` at `denoise` 0.5. The man far behind stays as he was.


## Combine SEGS

### SEGS Concat

`SEGS Concat` (`ImpactSEGSConcat`) puts the SEGs of several SEGS into one SEGS.

* When you connect `segs1`, the node adds `segs2`, and so on.
* A SEGS without SEGs is skipped.
* All SEGS must come from images of one size. A SEGS of another size than the first is left out, with an error in the log.

[![SEGS Concat puts the faces and the hand into one SEGS](../workflow/segs-concat.png)](../workflow/segs-concat.png)

* One `BBOX Detector (SEGS)` finds the two faces in [sam-two-people.png](../images/sam-two-people.png) with `bbox/face_yolov8m.pt`. A second one finds the hand of the woman on the arm of the man with `bbox/hand_yolov8s.pt` at `threshold` 0.3.
* `SEGS Concat` puts the three SEGs into one SEGS, so that one `DetailerDebug (SEGS/pipe)` refines the faces and the hand in one pass.
* Its `wildcard` gives each SEG its own prompt, from left to right (`[ASC]` and `[SEP]`): a full beard for the man, red nail polish for the hand, red lipstick for the woman. The crops before and after show the two faces and the hand, which now has red nails.

### SEGS Merge

`SEGS Merge` (`ImpactSEGSMerge`) makes one SEG of all SEGs of a SEGS, so that a Detailer refines them in one crop.

* The bbox is the box around all bboxes, and the crop region is the box around all crop regions. The mask holds all masks.
* The label is `merged`, and the confidence is the lowest of the SEGs. The image and any ControlNet or IPAdapter of the SEGs are dropped.

[![SEGS Merge makes one SEG of the two eyes, so that the Detailer draws them as a pair](../workflow/segs-merge.png)](../workflow/segs-merge.png)

* `KSampler` makes a portrait of a woman with braided hair and freckles with `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`. `BBOX Detector (SEGS)` with `bbox/Eyes.pt` finds a SEG for each eye.
* `SEGS Merge` makes one SEG of the two. Its crop region holds both eyes, so `DetailerDebug (SEGS/pipe)` samples them in one crop, with the wildcard `(green eyes:1.1), detailed iris` at `denoise` 0.4.
* The crops before and after show that one crop: both eyes turn green and keep the same color and gaze. Two SEGs of their own would each be sampled alone, without the other eye in the crop.

### EmptySegs

`EmptySegs` returns a SEGS without SEGs and without an image size. `SEGS Concat` skips it. As one input of `Switch (Any)`, it is the choice without SEGs.

[![EmptySegs turns the hands of a Detailer off](../workflow/segs-empty.png)](../workflow/segs-empty.png)

* One `BBOX Detector (SEGS)` finds the two faces in [sam-two-people.png](../images/sam-two-people.png), a second one the hand on the arm of the man.
* `Switch (Any)` gets `EmptySegs` at `input1` and the hands at `input2`. `SEGS Concat` adds what the switch passes on to the faces.
* With `select` 1 the switch passes on `EmptySegs`, so `Count Elts in SEGS` counts 2 and the Detailer refines the faces only: a beard for him, red lipstick for her, the hand as it was. With `select` 2 the hand goes to the Detailer too, without a change to the wiring. Give it a prompt of its own then, as in the [SEGS Concat](#segs-concat) workflow.

To choose one of several SEGS, use `Switch (Any)`. `Switch (SEGS/legacy)` (`SEGSSwitch`) is the same node under an older name. [Switch](switch.md) explains it.

### Example

[![Combine the SEGS of two detectors and merge two faces](../workflow/segs-combine.png)](../workflow/segs-combine.png)

* A `BBOX Detector (SEGS)` looks for faces, and a `SEGM Detector (SEGS)` looks for people in [sam-two-people.png](../images/sam-two-people.png).
* `SEGS Concat` puts the faces and the people into one SEGS. `Count Elts in SEGS` counts its SEGs.
* `SEGS Filter (label)` with the label `face` takes the faces back out. The people are in its `remained_SEGS`.
* `SEGS Merge` makes one SEG of the two faces. `SEGSPreview` shows it from `fallback_image_opt`, because a merged SEG carries no image.


## Separate the face, the body and the background

A detector looks at the whole picture and gives one SEGS of what it finds. To refine the faces, the rest of the people and the background in three different ways, run two detectors on the same picture and make the three SEGS from their results.

[![The faces, the people without their faces and the rest of the picture as three SEGS](../workflow/segs-face-body-rest.png)](../workflow/segs-face-body-rest.png)

* `BBOX Detector (SEGS)` with `bbox/face_yolov8m.pt` gives the faces: SEGS 1.
* `SEGM Detector (SEGS)` with `segm/person_yolov8m-seg.pt` gives the people, each with its shape as the mask.
* `Pixelwise(SEGS - SEGS)` takes the masks of the faces out of the masks of the people: SEGS 2. Each SEG keeps its crop region, so a Detailer still sees the whole person around the mask it refines.
* `SEGS to MASK (combined)` and `Invert Mask` make a mask of everything that is not a person. `MASK to SEGS` with `combined` on turns it into one SEG: SEGS 3.
* Give each SEGS to a Detailer of its own, with its own prompt, ControlNet or IPAdapter, and give the image of one Detailer to the next.
* `Pixelwise(SEGS - SEGS)` drops the ControlNet and the IPAdapter of the SEGs. Attach them after it.
* A face of a BBOX detector is a box, so SEGS 2 has a box cut out. For the shape of the face, run a [SAM Detector](detectors.md#sam-detector) on the faces or use a segmentation model for faces.
* For a tile upscale, `Make Tile SEGS` takes SEGS in `filter_out_segs_opt` to leave them out of the tiles, or in `filter_in_segs_opt` to tile only them.


## Change SEGS

### Masks

`Dilate Mask (SEGS)` (`ImpactDilateMaskInSEGS`) and `Gaussian Blur Mask (SEGS)` (`ImpactGaussianBlurMaskInSEGS`) change the mask of every SEG.

* A positive `dilation` grows the mask, and a negative `dilation` shrinks it. 0 leaves the mask as it is.
* `kernel_size` and `sigma` set how strongly the edges of the mask are softened. `kernel_size` 0 leaves the mask as it is.
* The bbox and the crop region stay as they are, so a mask cannot grow past its crop region.
* To cut the masks of SEGS with a mask or with other SEGS, use `Pixelwise(SEGS & MASK)`, `Pixelwise(SEGS & SEGS)` or `Pixelwise(SEGS - SEGS)`.

[![The masks of SEGS dilated and blurred](../workflow/segs-masks.png)](../workflow/segs-masks.png)

* The `BBOX Detector (SEGS)` finds the faces in [sam-two-people.png](../images/sam-two-people.png), with `dilation` 0.
* `Dilate Mask (SEGS)` with 30 grows the masks. `Gaussian Blur Mask (SEGS)` then softens their edges.
* Three `SEGS to MASK (combined)` nodes show the masks after each step.

### Labels

`SEGS Assign (label)` (`ImpactSEGSLabelAssign`) gives the SEGs new labels.

* Write the labels in `labels`, separated by commas, in the order of the SEGs. The first SEG gets the first label.
* With fewer labels than SEGs, the last SEGs keep their labels. A warning in the log says when the numbers differ.
* `[LAB]` in the wildcard of a Detailer chooses a prompt by label. See [Special Syntax for Detailer Wildcard](ImpactWildcard.md#special-syntax-for-detailer-wildcard).

[![SEGS Assign (label) names the two faces for a prompt each](../workflow/segs-label-assign.png)](../workflow/segs-label-assign.png)

* `BBOX Detector (SEGS)` finds the two faces in [sam-two-people.png](../images/sam-two-people.png). Both have the label `face`, and the face of the woman comes first.
* `SEGS Assign (label)` with `woman, man` gives the first SEG the label `woman` and the second the label `man`.
* The `wildcard` of `Detailer (SEGS/pipe)` starts with `[LAB]` and has a prompt for `[woman]` and one for `[man]`. With `SD1.5/epicrealism_naturalSinRC1VAE.safetensors` and `denoise` 0.45, the man gets a full dark beard and the woman red lipstick.
* With these labels, `SEGS Filter (label)` can also keep one of the two, such as `man`.

### The image a SEG carries

A SEG can carry an image of its crop region. `BBOX Detector (SEGS)`, `SEGM Detector (SEGS)` and `Bounding Boxes to SEGS` put the crop of their image there, and `SEGSDetailer` puts its result there. `MASK to SEGS` and `SEGS Merge` make SEGs without an image.

* `SEGSPreview`, `SEGSToImageList` and `Picker (SEGS)` show that image. They use `fallback_image_opt` only for a SEG without an image.
* `SEGSDetailer` refines that image in place of a crop of its `image` input.
* `SEGSPaste` pastes that image, unless `ref_image_opt` is connected. With neither, it pastes nothing for that SEG.
* `Detailer (SEGS)` always crops its `image` input and does not read that image.

`Set Default Image for SEGS` puts the crop of `image` into every SEG.

* With `override` enabled, the crop replaces the image that a SEG carries. With `override` disabled, only SEGs without an image get the crop.
* When `image` has another size than the SEGS, the SEGS are scaled to it first.
* A SEG without an image, such as one of `SEGS Merge`, gets one this way for `SEGSPreview` or `Picker (SEGS)`.

`Remove Image from SEGS` takes the image out of every SEG. After it, `SEGSDetailer` refines a crop of its `image` input, and the preview nodes show `fallback_image_opt`.

[![Set Default Image for SEGS and Remove Image from SEGS around a 2x upscale](../workflow/segs-image.png)](../workflow/segs-image.png)

* `BBOX Detector (SEGS)` finds the two faces in [sam-two-people.png](../images/sam-two-people.png). Each SEG carries the crop of the photo. `Upscale Image (using Model)` with `RealESRGAN_x2.pth` makes the photo 2048x1152.
* `Set Default Image for SEGS` with `override` enabled scales the SEGS to the 2x picture and puts its crops into them. Without it, the SEGs would keep the crops of the small photo, stretched to the new size, and `SEGSDetailer` would refine those.
* `SEGSDetailer` with `SD1.5/epicrealism_naturalSinRC1VAE.safetensors` refines the crops at `denoise` 0.25, and `SEGSPaste` pastes them into the 2x picture: the soft faces of the upscale get sharp skin and eyes.
* The upper `SEGSPreview` shows the crops that `Set Default Image for SEGS` put in. After `Remove Image from SEGS`, the lower one shows the crops of its `fallback_image_opt`, the finished picture: the same faces after the Detailer.

### Single SEGs

To change single SEGs, take the SEGS apart, change its elements and put them together again. The nodes in between run once for each SEG.

#### Decompose and Assemble

* `Decompose (SEGS)` (`ImpactDecomposeSEGS`) returns the header of the SEGS (`SEGS_HEADER`, the size of the image) and a list with one element (`SEG_ELT`) for each SEG.
* A node that takes a `SEG_ELT` runs once for each element of the list.
* `Assemble (SEGS)` (`ImpactAssembleSEGS`) puts the first header it gets and all elements it gets into one SEGS.
* So with a list of SEGS, one for each image, `Assemble (SEGS)` makes one SEGS of all of them. [Decompose (SEGS list) / Assemble (SEGS list)](segs_list.md) keeps the list.

[![Decompose (SEGS) and Assemble (SEGS) around a node that changes each face](../workflow/segs-decompose-assemble.png)](../workflow/segs-decompose-assemble.png)

* `BBOX Detector (SEGS)` finds the two faces in [sam-two-people.png](../images/sam-two-people.png), with `dilation` 0: each mask is the box of the face.
* `Decompose (SEGS)` gives one element for each face, so `Dilate Mask (SEG_ELT)` runs twice and grows each mask by 20 pixels.
* `Assemble (SEGS)` puts the header and the two changed elements into one SEGS again, and `Detailer (SEGS/pipe)` refines it like the SEGS of a detector: with a prompt for each face, the man gets a full beard and the woman red lipstick.

#### Read the parts of a SEG

`From SEG_ELT` (`ImpactFrom_SEG_ELT`) returns the parts of an element: `seg_elt` (the element itself), `cropped_image` (the image it carries, see [The image a SEG carries](#the-image-a-seg-carries)), `cropped_mask`, `crop_region`, `bbox`, `control_net_wrapper`, `confidence` and `label`.

* The mask has the size of the crop region, not of the image.
* `crop_region` and `bbox` go to `From SEG_ELT crop_region` and `From SEG_ELT bbox` for their numbers ([The coordinates of a SEG](#the-coordinates-of-a-seg)), or back into `Edit SEG_ELT`.

[![From SEG_ELT cuts out each person and saves it under its label](../workflow/segs-from-seg-elt.png)](../workflow/segs-from-seg-elt.png)

* `SEGM Detector (SEGS)` with `segm/person_yolov8m-seg.pt` finds the two people in [sam-two-people.png](../images/sam-two-people.png). `Decompose (SEGS)` gives `From SEG_ELT` one element for each, so every node after it runs twice.
* `cropped_image` is the crop region of each person. `cropped_mask` holds the shape of the person, in a mask as large as that crop region.
* `Dilate Mask` with -6 pulls the mask in from the edge of the person, and `Gaussian Blur Mask` softens that edge. `Invert Mask` and `Join Image with Alpha` make the rest of the crop see-through: each person cut out.
* `label` is `person` for both and goes to the `filename_prefix` of `Save Image`, so the cut-outs are saved as `person_...png`. `confidence` is the score of the detector, about 0.96 and 0.93.

#### Edit a SEG

`Edit SEG_ELT` (`ImpactEdit_SEG_ELT`) returns the element with the parts that you connect in place of its own. The parts that you leave open stay as they are.

* Its inputs take what `From SEG_ELT` returns: `cropped_image_opt`, `cropped_mask_opt`, `crop_region_opt`, `bbox_opt`, `control_net_wrapper_opt`, `confidence_opt` and `label_opt`.
* With `From SEG_ELT` and `Edit SEG_ELT`, any node that changes a mask or an image works on each SEG.
* A new mask or image must keep the size of the crop region.

[![Decompose (SEGS), From SEG_ELT, Edit SEG_ELT and Assemble (SEGS)](../workflow/segs-manipulation-v2.png)](../workflow/segs-manipulation-v2.png)

* `BBOX Detector (SEGS)` with `dilation` 0 finds the two faces in [sam-two-people.png](../images/sam-two-people.png): each mask is the box of the face.
* `Decompose (SEGS)` gives `From SEG_ELT` one element for each face, so every node after it runs twice.
* `Gaussian Blur Mask` softens the `cropped_mask` of each element, and `Edit SEG_ELT` puts it in place of the old mask. The other parts of the element stay as they are. `Assemble (SEGS)` makes a SEGS of the elements again.
* The two mask previews show the boxes as detected and the soft masks after `Edit SEG_ELT`. `Detailer (SEGS/pipe)` refines the faces through the soft masks, with a prompt for each face: a beard for him, red lipstick for her.

#### Change the mask or the bbox of one SEG

`Dilate Mask (SEG_ELT)` (`ImpactDilate_Mask_SEG_ELT`) grows the mask of an element by `dilation` pixels, or shrinks it with a negative value. It does for one element what `Dilate Mask (SEGS)` does for all. The mask cannot grow past the crop region.

`ScaleBy BBOX (SEG_ELT)` (`ImpactScaleBy_BBOX_SEG_ELT`) scales the bbox around its middle by `scale_by` and clears the mask outside the new bbox. The crop region stays as it is.

* A `scale_by` below 1 cuts the mask to a smaller box in the middle of the object.
* A `scale_by` above 1 leaves the mask and makes the bbox larger. A Detailer with `guide_size_for` set to `bbox` upscales the crop by `guide_size` divided by the shorter side of the bbox, so it then upscales less.
* The node fails on a SEG that holds a mask for each frame of a video.

[![ScaleBy BBOX (SEG_ELT) and Dilate Mask (SEG_ELT) keep a smile in the middle of each face](../workflow/segs-elt-mask.png)](../workflow/segs-elt-mask.png)

* `BBOX Detector (SEGS)` with `dilation` 0 finds the two faces in [sam-two-people.png](../images/sam-two-people.png). Each mask is the box of the face, and `Decompose (SEGS)` gives one element for each.
* `ScaleBy BBOX (SEG_ELT)` with 0.6 cuts each mask to the middle of the face: the eyes, the nose and the mouth. `Dilate Mask (SEG_ELT)` with 10 grows that box again a little, so that its edge does not run through the mouth.
* `DetailerDebug (SEGS/pipe)` asks for a smile on each face at `denoise` 0.5. Only the middle of each face is redrawn: both smile, and the hair, the ears and the outline of the face stay as in the photo.


## Give SEGS a ControlNet or an IPAdapter

These nodes attach a ControlNet or an IPAdapter to every SEG. The Detailer applies it when it refines that SEG. A second node of this kind adds to the first, and the Detailer applies both.

### ControlNetApply (SEGS)

`ControlNetApply (SEGS)` (`ImpactControlNetApplyAdvancedSEGS`) attaches a ControlNet.

* `control_net` is a ControlNet model, such as the output of `Load ControlNet Model`.
* The control image of each SEG comes from `control_image` when it is connected. The node scales `control_image` to the size of the image of the SEGS and crops it to the crop region that each SEG has when the node runs.
* So a node that changes crop regions, such as `Apply Crop Region Hook (SEGS)` ([Detailer hooks](detailer_hooks.md)), goes before this node. After it, the control image no longer fits the crop region.
* Without `control_image`, a `segs_preprocessor` makes the control image from the upscaled crop while the Detailer runs. The Preprocessor Provider nodes of the Inspire Pack give a `SEGS_PREPROCESSOR`.
* With neither, the crop itself is the control image.
* `strength`, `start_percent` and `end_percent` work as in ComfyUI's `Apply ControlNet`. The percentages count on the full schedule. A Detailer with `denoise` 0.5 samples only the second half, so there an `end_percent` of 0.5 has no effect.
* `vae` is passed on to ComfyUI's ControlNet, for models that need one.
* `attn_mask` is a mask of the whole picture. The node scales it to the size of the image of the SEGS and cuts it to the crop region of each SEG. The ControlNet then acts only where the mask is set, and a gray value weakens it there. Without `attn_mask`, the ControlNet acts on the whole crop of each SEG.
* `SEGS Merge`, `Pixelwise(SEGS & MASK)`, `Pixelwise(SEGS & SEGS)` and `Pixelwise(SEGS - SEGS)` drop the ControlNet of the SEGs. Attach it after them.
* In `SEGSDetailer For Video (SEGS/pipe)` and `Detailer For Video (SEGS/pipe)`, the ControlNet needs the ComfyUI-Advanced-ControlNet extension.

[![ControlNetApply (SEGS), SEGSPreview (CNET Image) and ImpactControlNetClearSEGS](../workflow/segs-controlnet.png)](../workflow/segs-controlnet.png)

* `BBOX Detector (SEGS)` finds the two faces of [sam-two-people.png](../images/sam-two-people.png).
* `ControlNetApply (SEGS)` attaches the tile ControlNet `SD1.5/control_v11f1e_sd15_tile_fp16.safetensors` with the photo itself as `control_image`. `SEGSPreview (CNET Image)` shows the part of the photo that each face gets.
* `ImpactControlNetClearSEGS` takes the ControlNet off the same SEGS.
* Both `DetailerDebug (SEGS/pipe)` nodes redraw the faces with `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`, `denoise` 0.9, 28 steps and the same seed. Their `wildcard` gives each face its own prompt, from left to right (`[ASC]` and `[SEP]`, see [Special syntax for Detailer wildcard](ImpactWildcard.md#special-syntax-for-detailer-wildcard)), so the man stays a man and the woman a woman. `noise_mask` is disabled: each Detailer samples its whole crop region and pastes back only the box of the face. The `cropped` and `cropped_refined` outputs show the crops before and after, next to the whole picture.
* With the ControlNet, both crops keep what the photo shows: the same pose, outline and hair, with sharper faces. Without it, the Detailer draws other people into the crops, another man and another woman in front of another background, and the boxes pasted back do not fit the picture.

#### Deprecated ControlNetApply node

`ControlNetApply (SEGS) - DEPRECATED` (`ImpactControlNetApplySEGS`) is the older node, without `start_percent`, `end_percent` and `vae`. It applies the ControlNet to the positive conditioning only. Node search hides it.

* To move a workflow over, put `ControlNetApply (SEGS)` in its place, connect the same `segs`, `control_net`, `segs_preprocessor` and `control_image`, and set the same `strength`.
* Leave `start_percent` at 0 and `end_percent` at 1. The Detailer then gives the same picture as with the old node.

#### A ControlNet on the conditioning

Since V9.5, a ControlNet that ComfyUI's `Apply ControlNet` puts on the conditioning of a Detailer also fits each SEG.

* The Detailer cuts the hint of that ControlNet to the crop region of each SEG, at the resolution of the hint. Before, each SEG got the whole hint squeezed into its crop, and the edges or the depth of another part of the picture steered the refined area.
* This holds for `FaceDetailer`, `FaceDetailer (pipe)`, `MaskDetailer (pipe)`, `Detailer (SEGS)`, `Detailer (SEGS/pipe)`, `Detailer (SEGS) with auto retry`, the `DetailerDebug` nodes and `SEGSDetailer`. The video Detailers are not changed.
* Only the hints of ComfyUI's ControlNet and T2I-Adapter are cut. The Reference ControlNet, ControlNet++ and SparseCtrl of Advanced-ControlNet keep their hint.
* The conditioning that went in keeps its whole hint, so a sampler after the Detailer can use it again.
* A `wildcard` of the Detailer replaces the positive conditioning, and with it the ControlNet that `Apply ControlNet` put on it. Only the negative keeps its ControlNet: with the tile ControlNet of the workflow above, the faces come out as white and black patches. Start the wildcard with `[CONCAT]`: it is then added to the positive conditioning, which keeps its ControlNet. `ControlNetApply (SEGS)` works with either.
* `Apply ControlNet` works for every SEG that the Detailer refines. `ControlNetApply (SEGS)` works for the SEGs you give it, so two SEGS can get two different ControlNets, and its `segs_preprocessor` sees the upscaled crop.

[![Apply ControlNet on the conditioning of a Detailer holds each face](../workflow/segs-controlnet-conditioning.png)](../workflow/segs-controlnet-conditioning.png)

* `Apply ControlNet` puts the tile ControlNet `SD1.5/control_v11f1e_sd15_tile_fp16.safetensors` with the whole photo as its image on the positive and the negative conditioning. `ToBasicPipe` gives that conditioning to the Detailer.
* `DetailerDebug (SEGS/pipe)` redraws the two faces of the [ControlNetApply (SEGS)](#controlnetapply-segs) workflow with the same settings: `denoise` 0.9, `noise_mask` disabled and a prompt for each face, here behind `[CONCAT]`.
* Each face gets the part of the hint around its crop region, so the crops after the Detailer keep the people of the photo, sharper.

### SEGSPreview (CNET Image)

`SEGSPreview (CNET Image)` (`SEGSPreviewCNet`) shows the control image of each SEG.

* It shows the crop of the `control_image` of the last `ControlNetApply (SEGS)`.
* A SEG without a `control_image` shows a black square. A `segs_preprocessor` makes its image only while the Detailer runs, and the `cnet_images` output of the Detailer shows it.
* The `IMAGE` output holds the control images only.
* When `IPAdapterApply (SEGS)` was the last of these nodes, the SEGs carry no control image there and the node stops with an error. Connect it before `IPAdapterApply (SEGS)`.

[![SEGSPreview (CNET Image) shows the control image of each face](../workflow/segs-preview-cnet.png)](../workflow/segs-preview-cnet.png)

* `Detect Edges (Canny)` makes a picture of the edges of [sam-two-people.png](../images/sam-two-people.png). `ControlNetApply (SEGS)` attaches the Canny ControlNet `SD1.5/control_v11p_sd15_canny_fp16.safetensors` to the two faces, with the edges as `control_image`.
* `SEGSPreview (CNET Image)` shows the part of the edges that each face gets: its crop region. This is what the Detailer will follow.
* `DetailerDebug (SEGS/pipe)` redraws the faces at `denoise` 0.6 with a prompt for each face. Its crops before and after show the same faces along the same edges, sharper.

### IPAdapterApply (SEGS)

`IPAdapterApply (SEGS)` (`ImpactIPAdapterApplySEGS`) attaches an IPAdapter.

* It needs the ComfyUI IPAdapter Plus extension. The `ipadapter_pipe` comes from `IPAdapterModelHelper //Inspire` of the Inspire Pack.
* The node scales `reference_image` to the size of the image of the SEGS. Each SEG gets the part of it around its crop region, `context_crop_factor` times the size of the crop region.
* `weight`, `weight_type`, `start_at`, `end_at`, `combine_embeds` and `neg_image` go to `IPAdapterAdvanced` of IPAdapter Plus. `weight_v2` is its FaceID v2 weight.
* Of the three choices of `weight_type`, IPAdapter Plus knows only `linear`. It treats `original` and `channel penalty` as `linear`.
* `noise`, `unfold_batch` and `faceid_v2` are not passed on and change nothing.

A tile upscale samples each tile with one prompt for the whole picture, so the prompt cannot say what each tile shows. `IPAdapterApply (SEGS)` gives each tile the IPAdapter of its own part of the picture instead.

[![IPAdapterApply (SEGS) gives each tile of an upscale the IPAdapter of its own part of the picture](../workflow/segs-ipadapter.png)](../workflow/segs-ipadapter.png)

* `Load Image` loads [blue-hair-cherry-blossoms.png](../images/inputs/blue-hair-cherry-blossoms.png), a 512x768 picture made with `SD1.5/dreamshaper_7.safetensors`. Put it into `ComfyUI/input`.
* `Upscale Image By` makes it 1024x1536. `Make Tile SEGS` cuts that into tiles of 512 pixels, with `crop_factor` 1.5, `min_overlap` 64 and `mask_irregularity` 0.7.
* Both `Detailer (SEGS/pipe)` nodes sample every tile again with the same checkpoint at `denoise` 0.65, with 25 steps and the same seed. The prompt of the tiles is only `best quality, highly detailed`.
* `IPAdapter Model Helper (Inspire)` with the preset `SD1.5 Plus` gives the `ipadapter_pipe`. `IPAdapterApply (SEGS)` with `weight` 0.8 gives each tile the IPAdapter of the upscaled picture around its crop region, with `context_crop_factor` 1.2.
* Without an IPAdapter, the tiles draw what the prompt allows: the hair turns pink and grey, the T-shirt becomes a blouse with buttons, and the stone wall a sofa.
* With `IPAdapterApply (SEGS)`, each tile keeps what it showed: the light blue hair, the T-shirt, the ripped jeans, the stone wall and the path under the cherry trees. The face is drawn again too, with other eyes. A lower `denoise` keeps more of it.

### ImpactControlNetClearSEGS

`ImpactControlNetClearSEGS` removes every ControlNet and IPAdapter from the SEGs.

* Use it to refine SEGS that carry a ControlNet once more without it. The `segs` output of a Detailer passes on the SEGS it got, ControlNet included.
* The image, the mask and the crop region of each SEG stay as they are.

[![ImpactControlNetClearSEGS lets a second Detailer change the faces](../workflow/segs-controlnet-clear.png)](../workflow/segs-controlnet-clear.png)

* Detailer 1 redraws the two faces of [sam-two-people.png](../images/sam-two-people.png) with the tile ControlNet of the [ControlNetApply (SEGS)](#controlnetapply-segs) workflow, at `denoise` 0.9: the same people, sharper.
* Its `segs` output still carries that ControlNet. `ImpactControlNetClearSEGS` takes it off, and Detailer 2 gives the faces a prompt each at `denoise` 0.55: a full dark beard for the man and red lipstick for the woman.
* The lower picture is Detailer 2 on the `segs` of Detailer 1 as they are. The tile ControlNet still pulls each crop toward the photo, and the beard comes out thin and grey.
