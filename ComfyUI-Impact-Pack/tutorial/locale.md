# Language of the nodes

The Impact Pack carries translations of its nodes. When the language of ComfyUI is set to one of them (**Settings** > **Comfy** > **Locale** > **Language**), node titles, input and output names, widget names, descriptions and tooltips are shown in that language.

| Language | Nodes translated |
| --- | --- |
| Korean (`ko`) | 76 of the 212 nodes |
| Simplified Chinese (`zh`) | all 212 nodes |

* A node without a translation is shown in English.
* The tutorials use the English names.
* Only what is displayed changes. A workflow saved in one language loads in any other, and widget values, option values and node IDs are the same.

The picture below is the [SAM3 example](detectors.md#sam-sam2-and-sam3-models) with the language set to Korean. The two `SAMDetector` nodes and `SEGS to MASK (combined)` have a Korean translation. `BBOX Detector (SEGS)` and `SAMLoader (Impact)` do not have one yet.

[![The SAM3 example in Korean](../workflow/sam3-detectors-ko.png)](../workflow/sam3-detectors-ko.png)

* The English descriptions and tooltips are the source of the translations.
* 81 of the 212 nodes are defined on the V3 schema of ComfyUI. A tool that reads `/object_info` itself sees the V3 form for these nodes: a combo input is `["COMBO", {"options": [...]}]` in place of `[[...], {...}]`.
