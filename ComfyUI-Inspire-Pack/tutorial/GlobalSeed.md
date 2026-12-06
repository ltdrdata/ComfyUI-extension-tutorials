# Global Seed, Seed Logger and Global Sampler

`Global Seed (Inspire)` sets the seeds of every sampler of a workflow from one node, and `Global Sampler (Inspire)` sets their `sampler_name` and `scheduler`. Neither needs a link: they act when you click **Run**, before any node of the workflow runs. `Seed Logger (Inspire)` keeps a list of the seeds that the last runs used.

* The three nodes are in **Add Node** > `InspirePack` > `Prompt`.
* The [tutorial video](https://www.youtube.com/watch?v=gmmuToLuAO8) shows an older version of ComfyUI and of the node.

## The smallest example

1. Save the picture below and drag the file onto the canvas. The workflow uses the SD1.5 checkpoint epiCRealism, `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`. Select a checkpoint that you have.
2. Click **Run**. The page then looks like the picture.

[![Global Seed gives the seed 103 to both samplers](../workflow/global-seed.png)](../workflow/global-seed.png)

* The workflow compares two `cfg` values on one prompt, an old fisherman in a yellow raincoat on a harbour pier: `KSampler` samples it at `cfg` 3, `KSampler (Advanced)` at `cfg` 7. Such a comparison needs the same seed on both sides.
* Before the Run, `Global Seed (Inspire)` held `value` 102, `mode` `control_before_generate` and `action` `increment`. The `seed` of `KSampler` held 1, the `noise_seed` of `KSampler (Advanced)` 2, and the `seed` of `Seed Logger (Inspire)` 3.
* At **Run**, Global Seed added 1 to its value and gave 103 to all three. The widgets show the seeds that the run used.
* With one seed, the two pictures keep one scene: the same pose, the same yellow coat over a brown cardigan, a boat moored on the left. What differs is what `cfg` changes: at 7 the picture has more contrast and detail, and the beanie has become a cap.
* `value` now shows 103, and `last_seed` shows 102, the value before the Run.
* The box of `Seed Logger (Inspire)` shows the seed of the run.
* Global Seed and Seed Logger are output nodes, so they run without a link.
* Click **Run** again: every seed becomes 104, and both pictures change together.

[![Two runs: every seed becomes 103, then 104](../video/global-seed.gif)](../video/global-seed.mp4)

* The video shows the two runs. The nodes are moved closer together there, and the workflow is the same. Click the picture for the video file.

## Global Seed

`Global Seed (Inspire)` (`GlobalSeed //Inspire`) changes every number widget named `seed` or `noise_seed` in the workflow: the seeds of `KSampler`, `KSampler (Advanced)`, `RandomNoise`, the samplers and detailers of the Inspire and Impact Packs, `Seed Logger (Inspire)`, and any other node with such a widget.

* It works when the page sends the prompt to the server. The server writes the seeds into the prompt before any node runs, and the page then writes them into the widgets.
* The workflow saved in the pictures of the run holds the seeds that the run used.
* It reaches the nodes inside a subgraph too. See [Nodes inside a subgraph](#nodes-inside-a-subgraph).
* It leaves alone a seed that comes through a link from another node. See [Keeping a seed out](#keeping-a-seed-out).
* A muted or bypassed node is not part of the prompt, so Global Seed does not reach it.
* It needs no link and has no output.
* Put one Global Seed in a workflow. With two, only one of them counts.

### action and mode

`action` decides which seeds the nodes get. `mode` decides whether `value` changes before the seeds are given out or after.

* `fixed` gives `value` to every node.
* `increment` and `decrement` add or take 1 from `value`, and give the result to every node.
* `randomize` picks a random number from 0 to 4294967295 and gives it to every node.
* `increment for each node`, `decrement for each node` and `randomize for each node` give the first node the seed of Global Seed and each next node one more, one less, or a random number. The order is the order of the nodes in the prompt that the page sends.
* `control_before_generate` changes `value` first and gives out the new value. `value` then shows the seed of the run.
* `control_after_generate` gives out `value` as it is and changes it after. `last_seed` then shows the seed of the run, and `value` the seed of the next run.
* `last_seed` always shows the value that `value` held before the Run.
* With a **Batch Count** of 3 next to **Run**, one click sends three prompts, and each gets the next seeds: 101, 102 and 103 with `increment`.

The seeds that a Run gave to `KSampler`, `KSampler (Advanced)` and `Seed Logger (Inspire)`, in this order, with `value` 100 before the Run. R stands for a random number.

| `action` | `control_before_generate` | `value`, `last_seed` after | `control_after_generate` | `value`, `last_seed` after |
| --- | --- | --- | --- | --- |
| `fixed` | 100, 100, 100 | 100, 100 | 100, 100, 100 | 100, 100 |
| `increment` | 101, 101, 101 | 101, 100 | 100, 100, 100 | 101, 100 |
| `decrement` | 99, 99, 99 | 99, 100 | 100, 100, 100 | 99, 100 |
| `randomize` | R, R, R | R, 100 | 100, 100, 100 | a new R, 100 |
| `increment for each node` | 101, 102, 103 | 101, 100 | 100, 101, 102 | 101, 100 |
| `decrement for each node` | 99, 98, 97 | 99, 100 | 100, 99, 98 | 99, 100 |
| `randomize for each node` | R1, R2, R3 | R1, 100 | 100, R2, R3 | a new R, 100 |

[![increment for each node gives 103, 104 and 105](../workflow/global-seed-each-node.png)](../workflow/global-seed-each-node.png)

* The same workflow as the first, with `action` `increment for each node`. `KSampler` got 103, `KSampler (Advanced)` 104 and Seed Logger 105.
* With two seeds, the two pictures no longer show one scene: at `cfg` 7 stands another man, at a railing. They no longer compare `cfg` alone. Use an action "for each node" when the samplers should make different pictures.

[![control_after_generate gives out 102 and then shows 103](../workflow/global-seed-after.png)](../workflow/global-seed-after.png)

* The same workflow with `mode` `control_after_generate` and `action` `increment`. The three nodes got 102, the value before the Run, and the two pictures are those of seed 102. Global Seed then shows 103, the seed of the next Run, and `last_seed` 102.

* The actions count from 0 to 4294967295 and go round. `increment` from 4294967295 gives 0, and `decrement` from 0 gives 4294967295.
* `value` takes larger numbers, and `increment` and `decrement` count on from them: `increment` from 5000000000 gives 5000000001. `randomize` stays within 0 to 4294967295. Up to V1.26 `increment` from a number above 4294967295 gives 0.

### The seed that a widget shows

The seed widget of a node shows the seed of the run, whatever its own `control_after_generate`.

* Global Seed decides the seed, and the `control_after_generate` of the node has no part in it. A new `KSampler` has `randomize`, and you can leave it so.
* After a **Batch Count** above 1, the widgets show the seeds of the last prompt.
* A seed on a subgraph node shows the seed of the run too.
* Up to V1.26 the widget shows the seed of the run only when its own `control_after_generate` is `fixed`. With `increment`, a node that ran with 101 shows 102. With `randomize`, it shows a random number. The run still used the seed of Global Seed, and the pictures of the run hold it.

### Keeping a seed out

[![A seed linked from Int, which Global Seed leaves alone](../workflow/global-seed-left-alone.png)](../workflow/global-seed-left-alone.png)

* Global Seed held 102 with `increment`, so its seed for this run was 103.
* `Int` holds 7. Its output is linked to the `seed` of `KSampler`, which ran with 7. A linked widget is grey and shows no number.
* `KSampler (Advanced)` got 103 from Global Seed and made the `cfg` 7 picture of the first example. The `cfg` 3 picture of seed 7 shows another man, in a wide hat. Keep a seed out like this when you like the picture of one sampler and want to try other seeds on the others.
* Click **Run** again: Global Seed gives 104 to `KSampler (Advanced)`, and the picture of `KSampler` stays as it is.
* A muted or bypassed node is not part of the prompt, so Global Seed does not reach it. Its own `control_after_generate` still changes its seed after each Run.

To link a seed, add `Int` (**Add Node** > `utilities` > `primitive`, or search for `Int`), and drag a link from its output onto the `seed` widget.

* The `Primitive` node of older workflows keeps a seed out in the same way. The node runs with the number of the `Primitive`, and the `control_after_generate` of the `Primitive` changes it. Up to V1.26 it does not keep a seed out: Global Seed replaces its number.
* Up to V1.25, after a Run, a linked seed widget holds the link in place of a number. When you remove the link, the widget shows `NaN`. Type a seed into it before the next Run. With `NaN`, the Run sends the old link in place of a seed, and when the linked node is gone, it stops with `Failed to convert an input value to a INT value`. Since V1.26 the widget keeps its number through a Run and shows it again when the link is removed.

To stop Global Seed for a while, mute or bypass it: right-click the node and use **Mode** or **Bypass**. Each node then runs with the seed in its widget and changes it with its own `control_after_generate`, and `$GlobalSeed.value$` stays as it is in a text.

### $GlobalSeed.value$ in a text

`$GlobalSeed.value$` in a text, such as `filename_prefix` of `Save Image`, becomes the value of Global Seed for the run.

[![$GlobalSeed.value$ in a text and in a file name](../workflow/global-seed-text.png)](../workflow/global-seed-text.png)

* `Text` holds `fisherman_$GlobalSeed.value$`. Its output is linked to `filename_prefix` of `Save Image` and to `Preview as Text`, which shows what both got: `fisherman_103`.
* `Save Image` saved the `cfg` 3 picture as `fisherman_103_00001_.png` in the `output` folder.
* The widgets keep the mark, so the next Run puts in the next value.
* The mark works in every text of the prompt. With `control_after_generate` it is the value before the change, the seed of the run.
* With an action "for each node", the mark is the seed of the first node.
* ComfyUI's own form `%Global Seed (Inspire).value%` in `filename_prefix` takes the number that the widget shows when you click Run. With `control_before_generate` that is the value before the change: it gave 100 where the seeds were 101.
* `%GlobalSeed.value%` names no node unless a node has the title `GlobalSeed`. It stays in the file name as it is.

### Pictures saved by a run

* The workflow in the pictures of a run holds each seed widget with the seed of the run.
* With `control_before_generate`, it holds Global Seed with the value of the run and `action` `fixed`. With `control_after_generate`, it holds Global Seed as it was before the Run. Drop such a picture on the canvas and click Run, and the run gets the same seeds.
* After an action "for each node", the picture holds Global Seed muted and as it was before the Run. No value of Global Seed gives each node its own seed again, so the run takes the seeds from the widgets of the nodes: a picture of a run with 101, 102 and 103 gave 101, 102 and 103 again. After that Run each node changes its seed with its own `control_after_generate`, as it does without Global Seed. Unmute Global Seed (right-click, **Mode** > **Always**) when you want new seeds from it.
* Up to V1.26 such a picture of a run with `control_before_generate` holds Global Seed with `fixed`, which gives every node its value: the same picture gave 101, 101 and 101. There, mute Global Seed before you click Run.
* Up to V1.26 the picture holds these values by position only. With the setting **Restore widget values by name** on, the page reads the values by name and gets the seeds and Global Seed as they were before the Run.

## Seed Logger

`Seed Logger (Inspire)` (`SeedLogger //Inspire`) writes its seed at the top of its box at every run.

[![Seed Logger after four runs](../workflow/seed-logger.png)](../workflow/seed-logger.png)

* Click **Run** four times. Global Seed gave 103, 104, 105 and 106, and the box keeps the last three: 106, 105 and 104. The pictures are those of the last Run, seed 106.
* `seed` is the number to write. Global Seed sets it like any other seed. A link from another node writes the number of that node.
* Without Global Seed, the own `control_after_generate` of Seed Logger changes `seed` after each run, as on a sampler.
* `seeds` is the box. You can edit or clear it.
* `limit` is the number of seeds that the box keeps. 0 keeps all.
* It returns nothing.
* With an action "for each node", Seed Logger gets a seed of its own, not the seed of a sampler. To log the seeds of the samplers, use an action without "for each node".
* With `randomize`, the box keeps the random seeds of the last runs, so you can find the seed of a picture that you liked.
* With a **Batch Count** above 1, the box holds the seed of every prompt. Up to V1.26 it can miss seeds: each prompt of the batch carries the box as it was when the page made that prompt, and the page makes the prompts before the first one has run. In a batch of three prompts that ran 3 seconds each, the box showed `103` and `101`, without `102`.
* Seed Logger does not run again when its seed and its box are the same as in the run before, and the box then stays as it is.

## Global Sampler

`Global Sampler (Inspire)` (`GlobalSampler //Inspire`) sets `sampler_name` and `scheduler` of every node that has both as widgets.

[![Global Sampler sets dpmpp_2m_sde and karras](../workflow/global-sampler.png)](../workflow/global-sampler.png)

* Global Sampler holds `dpmpp_2m_sde` and `karras`. Before the Run, `KSampler` held `euler` and `normal`, and `KSampler (Advanced)` `ddim` and `simple`. Now both show `dpmpp_2m_sde` and `karras`, and the run used them.
* With the same sampler, scheduler and seed on both sides, the pictures differ only by `cfg`: they are the pictures of the first example.
* It sets `KSampler (inspire)` and any other node with both widgets in the same way. `KSamplerSelect` has only `sampler_name` and `BasicScheduler` only `scheduler`. Both keep theirs.
* Like Global Seed, it works when the page sends the prompt, needs no link and has no output. Mute or bypass it to stop it.
* `scheduler` lists the schedulers of ComfyUI and the extra schedulers of the Inspire Pack, such as `AYS SD1` and `GITS[coeff=1.2]`. `KSampler` and `KSampler (Advanced)` of ComfyUI list only the schedulers of ComfyUI. Since V1.26 Global Sampler leaves the `scheduler` of such a node as it is and still sets its `sampler_name`: with `dpmpp_2m` and `AYS SD1`, `KSampler` runs with `dpmpp_2m` and its own scheduler. Up to V1.25, with an extra scheduler, **Run** shows `Invalid input: The value AYS SD1 for KSampler's scheduler is not available.`, and that sampler does not run. The samplers of the Inspire and Impact Packs take the extra schedulers.
* A widget linked from another node is left alone, and the other widget is still set. A `KSampler (inspire)` with `scheduler` linked from `Impact Scheduler Adapter` of the Impact Pack kept that scheduler and got the `sampler_name` of Global Sampler. A `KSampler` with `sampler_name` linked from the `Primitive` node kept its `heun` and got the scheduler of Global Sampler. Up to V1.26 a link does not keep a widget out: both nodes got the sampler and the scheduler of Global Sampler.

## Nodes inside a subgraph

Global Seed and Global Sampler reach the nodes inside a subgraph.

[![A seed promoted to the subgraph node shows the seed of the run](../workflow/global-seed-subgraph.png)](../workflow/global-seed-subgraph.png)

* The `KSampler` at `cfg` 3 was selected and turned into a subgraph with **Convert to Subgraph**. The page puts its `seed` on the subgraph node.
* Global Seed held 102 with `increment`. The `KSampler` inside and `KSampler (Advanced)` outside both got 103, and the two pictures are those of the first example.
* The subgraph node shows 103. The pictures of the run hold it on the subgraph node too.
* The page puts only a widget named `seed` on the subgraph node. A `noise_seed` inside, such as that of `KSampler (Advanced)`, does not show there, but Global Seed sets it all the same.
* In V1.25, the seeds on the subgraph node keep their old values, though the nodes inside run with the seeds of Global Seed. In V1.26, the subgraph node shows a random number when the `control_after_generate` of the node inside is `randomize`.
