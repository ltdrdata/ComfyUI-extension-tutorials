"""Writes the files of the evidence folder from the results of this folder: python evidence.py <out-dir>

measured.md has the tables in English. A LoRA of this machine is counted, not named; the LoRAs fetched for the measurement are public and named.
"""
import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
diff = json.loads((HERE / "results-differential.json").read_text())
real = {}
for file in ("results-real.json",):
    real.update({name: result for name, result in json.loads((HERE / file).read_text()).items() if name not in real or "loras" in result})
built = {name: result for name, result in diff.items() if "loras" in result}
same = [name for name, result in built.items() if result["layout by hand"] == result["layout by the pack"]]
out = ["# Named weights of LoRA Block Weight on real models\n",
       "ComfyUI 0.46.0, CPU. Each base model is built from its real file: a safetensors file is opened, of a GGUF file the header gives the structure. `common.py` lists the files, `manifest.tsv` the ones fetched for this.\n",
       "## The roles of the stacks\n",
       f"The body of each model as the pack reads it, against a reading by hand (`common.py`): the same stacks, roles and block counts on **{len(same)} of {len(built)}** models.\n",
       "| model | class in ComfyUI | body as the pack reads it: stack, role, blocks |", "| --- | --- | --- |"]
for name, result in built.items():
    layout = result["layout by the pack"]
    shown = (f"{layout[0][0]} to {layout[-1][0]}: {len(layout)} stacks, all {'/'.join(sorted({row[1] for row in layout}))}, {sum(row[2] for row in layout)} blocks" if len(layout) > 6
             else ", ".join(f"`{stack}` {role} {count}" for stack, role, count in layout))
    out.append(f"| {name} | {result['class']} | {shown} |")

out += ["\n## Every line against a second reading of the grammar\n",
        "`differential.py` gives each LoRA 58 lines, one at a time, and compares the value `load_lbw` gave each weight with the value `oracle.py` expects. `oracle.py` shares no code with the pack; "
        "it comes from the prototype the grammar was proposed with. LoRAs with the same blocks are tried twice at most. Of a LoRA from Civitai only the names and shapes of its weights are used: the values of a LoRA do not change its block weights.\n",
        "| model | LoRAs tried: real files / Civitai headers | lines | lines with a weight that differs | lines that stopped | blocks and sub-blocks in the order of the model |", "| --- | --- | --- | --- | --- | --- |"]
total = {"loras": 0, "lines": 0, "wrong": 0, "stopped": 0, "weights": 0}
by_spec, examples = {}, {}
for name, result in built.items():
    lines = [(spec, line) for row in result["loras"] for spec, line in row["lines"].items()]
    wrong, stopped = sum(bool(line.get("wrong")) for _, line in lines), sum("stopped" in line for _, line in lines)
    real_files = sum(row["real file"] for row in result["loras"])
    if result["loras"]:
        out.append(f"| {name} | {real_files} / {len(result['loras']) - real_files} | {len(lines)} | {wrong} | {stopped} | {sum(row['blocks as the pack sorts them'] for row in result['loras'])} of {len(result['loras'])} |")
    for key, value in (("loras", len(result["loras"])), ("lines", len(lines)), ("wrong", wrong), ("stopped", stopped), ("weights", sum(line.get("of", 0) for _, line in lines))):
        total[key] += value
    for spec, line in lines:
        tally = by_spec.setdefault(spec, [0, 0])
        tally[0] += 1
        tally[1] += not (line.get("wrong") or "stopped" in line)
        if "populated" in line:
            examples.setdefault(spec, {}).setdefault(name, line["populated"])
out.append(f"| **all** | {total['loras']} | {total['lines']} | **{total['wrong']}** | **{total['stopped']}** | |")
with_file = [name for name, result in built.items() if any(row["real file"] for row in result["loras"])]
out.append(f"\n{total['weights']:,} weight values were compared. A real LoRA file was tried on {len(with_file)} of the {len(built)} models, {sum(row['real file'] for result in built.values() for row in result['loras'])} files in all. "
           f"The models without a row have no LoRA that ComfyUI loads in this survey: {', '.join(name for name, result in built.items() if not result['loras'])}. Their roles are in the table above.\n")
out += ["### The lines\n", "`<vector>` is a vector made for each LoRA with 1, 0.5, 0 and 0.25 in turn. The last lines are ones that do not fit: they must warn and not stop.\n",
        "| line | times tried | times every weight had the expected value |", "| --- | --- | --- |"]
out += [f"| `{spec}` | {tried} | {right} |" for spec, (tried, right) in by_spec.items()]
SHOW = ["SD1.5", "SDXL", "FLUX.1", "FLUX.2 Klein 4B (GGUF)", "SD3 medium", "Qwen-Image", "Qwen-Image 2.1 (GGUF)", "Wan 2.1 T2V 14B (GGUF)", "Krea 2 (GGUF)", "Z-Image"]
PICKED = ["%default=0, base=1, all2of2=1", "%all=~[1,0.6,0.2]", "%default=0, base=1, double=1", "%single=0.5", "%default=0, base=1, double1of3=1", "%default=0, base=1, IN7-8=1, MID=1, OUT3-5=1",
          "%DOUBLE0-6=0.2, SINGLE12=0.4", "%double.text=0", "%all.cross=0.5", "%SD-OUTALL, MID=0.5"]
out += ["\n### What one line becomes on each model\n", "`populated_vector` of the first LoRA tried on each model.\n"]
for spec in PICKED:
    out += [f"`{spec}`\n", "```"] + [f"{name:28s} {examples[spec][name]}" for name in SHOW if name in examples.get(spec, {})] + ["```\n"]

out += ["## The lines on real weights\n",
        "`real_weights.py`: for each base model with a real LoRA file, LoRA Loader (Block Weight) patches a ModelPatcher of the model with each of six lines. Four weights of each block, a different four from block to block, "
        "are read from the model file, dequantized, and patched by ComfyUI's `calculate_weight` with the patches the node left. `share = <patched - base, full - base> / <full - base, full - base>`, where `full` is the weight with the whole LoRA "
        "from ComfyUI's own loader. A cell is the largest gap between the share and the value `oracle.py` expects, and the number of weights measured. ⚠ marks a line that does not fit that LoRA: the node warned and the values are the expected ones.\n",
        "| model (file) | LoRA | blocks / weights / sampled | base weights read as | " + " | ".join(f"line {i + 1}" for i in range(6)) + " |", "| --- | --- | --- | --- |" + " --- |" * 6]
specs, worst, measured = [], 0.0, 0
for name, result in real.items():
    row = next((row for row in result.get("loras", []) if "lines" in row), None)
    if row is None or not any(line["measured"] for line in row["lines"].values()):
        continue
    specs = list(row["lines"])
    cells = [f"{line['largest gap']:.4f} ({line['measured']})" + (" ⚠" if line["warned"] else "") for line in row["lines"].values()]
    worst, measured = max([worst] + [line["largest gap"] for line in row["lines"].values()]), measured + sum(line["measured"] for line in row["lines"].values())
    lora = f"`{row['lora'][len('fetched '):]}`" if row["lora"].startswith("fetched ") else "a LoRA of this machine"
    out.append(f"| {name} (`{result['file']}`) | {lora} | {row['blocks']} / {row['weights']} / {row['sampled']} | {', '.join(f'{how} {count}' for how, count in row['base weights read as'].items())} | " + " | ".join(cells) + " |")
out += ["", f"Largest gap: **{worst:.5f}** over {measured:,} measured values, on {sum(1 for r in real.values() if any(line['measured'] for row in r.get('loras', []) if 'lines' in row for line in row['lines'].values()))} base models. "
        "The patch of a LoRA is added to the weight, so a right strength gives a gap of 0. The same lines on the branch below this one, which does not read them, give gaps of 1.0, 0.8 and 0.5 on SD3.\n",
        "Not measured: LTXV, where the LoRA that ComfyUI loads is one of the 13B model and the base model on this machine is the 2B one, so no weight of it fits; and the models that have no LoRA in the table above. "
        "Of Stable Cascade C four weights were measured: the file of the model does not hold the other sampled weights under the names ComfyUI gives them.\n", "The lines:\n"]
out += [f"{i + 1}. `{spec}`" for i, spec in enumerate(specs)]
(OUT / "measured.md").write_text("\n".join(out) + "\n")

# the pictures: every family that was made, in the order of plan.json
NOT_MADE = {"lens": "Lens: the one LoRA found for it is of two characters without a name, and no pictures were made", "others": "SD2.1, Stable Cascade, Lumina 2, LTXV 0.9, Mochi, HunyuanDiT, Wan 2.1 1.3B: a LoRA file was fetched for the measurements of measured.md, and no pictures were made. "
                      "OmniGen2, PixArt-Sigma, Cosmos, SVD: no LoRA file that ComfyUI takes was found for them",
            "audio": "YuE2, a model of sound: a LoRA file was fetched for the measurements of measured.md, and no sound was made", "notdetected": "Kolors, CogVideoX: no model file on this machine that ComfyUI loads"}
# What a reader of a family's pictures must know of its LoRA or its run
NOTES = {"ssd1b": "No character LoRA is made for SSD-1B, so an SDXL LoRA is used. SSD-1B takes part of its blocks: of 21 tries of SDXL character LoRAs with and without their words "
                  "(`ssd1b/candidates-1.jpg`, `ssd1b/candidates-2.jpg`, with the lists beside them), this one showed its character best.",
         "sd3": "No character LoRA was found for SD3 medium: a style LoRA (yarn art).", "sd35": "No character LoRA was found for SD3.5 large: a style LoRA (anime).",
         "auraflow": "Civitai lists three LoRAs for AuraFlow v0.3, none of a character: a style LoRA (PVC figure), whose trigger words are in the prompt.",
         "flux3klein": "No character LoRA was found for FLUX.3 Klein: a style LoRA (paintings of Hammershoi).", "mageflow": "Few LoRAs exist for MageFlow: one of a character without a name (The Weevil).",
         "flux2dev": "The GGUF loader installed here puts the whole model on the card and leaves no room to sample, so the server of this family ran with `--reserve-vram 3`, and the lines are the first four. "
                     "Its prompt is set in daylight: at dusk the picture with this LoRA came out nearly black. Loaded in part like this, the model with a LoRA did not always give the same picture twice "
                     "(`flux2dev/again-reserve-vram.jpg`, at 768x768: Load LoRA of the core three times, three pictures, 0.8 to 7.9 apart); in the run shown every line gives the pixels of its vector.",
         "hidreamo1": "Civitai lists five LoRAs for HiDream-O1, one of a character (Samus Aran). With no word of her clothes in the prompt the LoRA changes the person, and she is hard to tell.",
         "ideogram4": "The prompt is a caption in JSON, as the model is trained. Without a LoRA the model gave its picture \"Image blocked by safety filter\" for six plain prompts of six and for every JSON caption of a man on the pier; "
                      "the caption of a clown on the pier is drawn. The prompts and pictures of those tries are in `ideogram4/probe-2.jpg`, `probe-2.txt`, `probe-3.jpg` and `probe-3.txt`.",
         "qwen": "On the fp8 file of this model, which is larger than the card, a LoRA gave another picture each run under ComfyUI 0.46.0, through Load LoRA of the core too "
                 "(`qwen/again-dynamic-vram.jpg`: three runs, three pictures). On the GGUF file the same check gives one picture for the core loader and the node (`qwen/again.json`), so the GGUF file is used.",
         "hidream": "As for Qwen-Image 2512: the fp8 file gave another picture each run with a LoRA (`hidream/again-dynamic-vram.jpg`), the GGUF file one picture (`hidream/again.json`), so the GGUF file is used.",
         "krea2": "Its GGUF file is not loaded by the ComfyUI-GGUF installed here, so the fp8 file is used, and on it a LoRA gives another picture each run, through Load LoRA of the core too "
                  "(`krea2/again-dynamic-vram.jpg`: three runs, three pictures, 7.6 to 9.8 apart on average). The lines that differ from their vector differ by 2.4 to 8.9 on average, no more than that run-to-run difference.",
         "acestep": "A model of sound. The picture of a sound is its spectrogram with the hash of its samples in the last rows, so two pictures are the same exactly when the sounds are. The sounds are in `acestep/sound`."}


def side_by_side(files, width, labels=None):
    """Pictures in a row, each as wide as given, with a line of words above each."""
    shown = [Image.open(file).convert("RGB") for file in files]
    shown = [picture.resize((width, width * picture.height // picture.width), Image.LANCZOS) for picture in shown]
    canvas = Image.new("RGB", (len(shown) * (width + 4) - 4, max(picture.height for picture in shown) + (16 if labels else 0)), "white")
    for at, picture in enumerate(shown):
        canvas.paste(picture, (at * (width + 4), 16 if labels else 0))
        if labels:
            ImageDraw.Draw(canvas).text((at * (width + 4) + 2, 2), labels[at], fill="black")
    return canvas


pair_of = {}
again = [0, 0, []]  # pictures with the pixels of the first run, pictures, the families where some differ
rows, same_lines, all_lines, not_made, sound, short, old = [], 0, 0, [], [], [], (HERE / "pending.txt").read_text().split() if (HERE / "pending.txt").exists() else []
for family in json.loads((HERE / "plan.json").read_text()):
    source = HERE / "pictures" / family
    if not (source / "pictures.md").exists() or family in old:
        not_made.append(NOT_MADE.get(family, family))
        continue
    (OUT / family).mkdir(exist_ok=True)
    for file in ("pictures.md", "record.json"):
        shutil.copy(source / file, OUT / family / file)
    # the sheet at a size a page shows: the pictures at full size stay on the machine that made them
    sheet = Image.open(source / "sheet.jpg").convert("RGB")
    sheet.thumbnail((1500, 20000), Image.LANCZOS)
    sheet.save(OUT / family / "sheet.jpg", quality=82)
    record = json.loads((source / "record.json").read_text())
    numbers = sorted({name[:2] for name in record if name.endswith("-line")})
    # the model without the LoRA beside the model with all of it
    pair_of[family] = side_by_side([source / "pictures" / "00-none.jpg", source / "pictures" / "01-line.jpg"], 512, ["LoRA not applied (the node bypassed)", "whole LoRA"])
    pair_of[family].save(OUT / family / "pair.jpg", quality=88)
    if "sound" in record:
        sound.append(f"{family}: {sum(record[n + '-line']['same sound as its vector'] for n in numbers)} of {len(numbers)} lines give the sound of their own `populated_vector`. "
                     f"A model of sound run twice does not give the same samples to the last bit, so sounds are compared by the level of their difference over the level of the sound: "
                     f"a line and its own vector differ by {record['sound']['largest difference of a line from its own vector']:.4f} at most, the same model run twice by {record['sound']['the node bypassed against the LoRA off line']:.4f}, "
                     f"two lines with different vectors by {record['sound']['smallest difference between two lines with different vectors']:.2f} at least.")
        rows.append(f"| [{family}]({family}/pictures.md) | {record['about']}{' ' + NOTES[family] if family in NOTES else ''} | {len(numbers)} | by sound, see above | [pair]({family}/pair.jpg), [sheet]({family}/sheet.jpg) |")
        (OUT / family / "sound").mkdir(exist_ok=True)
        for file in sorted((source / "pictures").glob("00-none.mp3")) + sorted((source / "pictures").glob("[0-9]*-line.mp3")):
            shutil.copy(file, OUT / family / "sound" / file.name)
        continue
    same = sum(record[n + "-line"]["pixels sha256"] == record[n + "-vector"]["pixels sha256"] for n in numbers)
    first = json.loads((HERE / "records-before-reorder" / f"{family}.json").read_text())
    drawn = [name for name, entry in record.items() if isinstance(entry, dict) and "pixels sha256" in entry]
    kept = sum(isinstance(first.get(name), dict) and first[name].get("pixels sha256") == record[name]["pixels sha256"] for name in drawn)
    again = [again[0] + kept, again[1] + len(drawn), again[2] + ([f"{family} ({kept} of {len(drawn)})"] if kept < len(drawn) else [])]
    same_lines, all_lines = same_lines + same, all_lines + len(numbers)
    rows.append(f"| [{family}]({family}/pictures.md) | {record['about']}{' ' + NOTES[family] if family in NOTES else ''} | {len(numbers)} | {same} | [pair]({family}/pair.jpg), [sheet]({family}/sheet.jpg) |")
    for folder in sorted(source.glob("probe-[0-9]")):
        shown = sorted(folder.glob("probe-*.jpg"))
        side_by_side(shown, 300, [f"prompt {at + 1}" for at in range(len(shown))]).save(OUT / family / f"{folder.name}.jpg", quality=82)
        for file in (f"{folder.name}.txt", f"{folder.name}.json"):
            shutil.copy(source / file, OUT / family / file)
    # the same model drawn several times, through Load LoRA of the core and through the node
    for file in sorted(source.glob("again*.json")):
        shutil.copy(file, OUT / family / file.name)
    for folder in sorted(source.glob("again-*/")):
        shown = sorted(folder.glob("again-*.jpg"))
        side_by_side(shown, 240, [file.stem[len("again-"):] for file in shown]).save(OUT / family / f"{folder.name}.jpg", quality=82)
    # the LoRAs tried for a family: one picture of the pairs, without the LoRA and with it, in the order of the list
    for folder in sorted(source.glob("candidates-[0-9]")):
        tried = (source / f"{folder.name}.txt").read_text().splitlines()
        sheet = Image.new("RGB", (3 * 612, ((len(tried) + 2) // 3) * 320), "white")
        for at in range(len(tried)):
            sheet.paste(side_by_side([folder / f"cand-{at:02d}-none.jpg", folder / f"cand-{at:02d}-whole.jpg"], 300, [f"{at + 1}: not applied", "whole LoRA"]), ((at % 3) * 612, (at // 3) * 320))
        sheet.save(OUT / family / f"{folder.name}.jpg", quality=85)
        shutil.copy(source / f"{folder.name}.txt", OUT / family / f"{folder.name}.txt")
    if same < len(numbers):
        short.append(f"{family} ({same} of {len(numbers)})")
pictures = (["# Pictures of named-weight lines\n",
            "`pictures.py` on a ComfyUI server with an RTX 4080. For each line of a family: one picture with the line as `block_vector`, and one with the `populated_vector` the node returned for it given back as `block_vector`. "
            "Everything else is the same in all pictures of a family, and the pixels are compared exactly. The lines of a family follow the roles its model has.\n",
            "The LoRA of a family is one of a character a viewer can tell, where one exists for the model. The prompt names a plain person and a place and says nothing of how the character looks or is dressed; "
            "it holds the word the LoRA was trained with only where the character does not show without it. Each family has a picture with the node bypassed, the model without the LoRA, to compare with.\n",
            f"A line and its own `populated_vector` give the same pixels in **{same_lines} of {all_lines}** lines, over {len(rows) - len(sound)} model families of pictures.\n"]
            + (["The families short of all their lines: " + ", ".join(short) + ". In each the same model run twice does not give the same picture, with Load LoRA of the core as with the node; the row of the family says how that was measured.\n"] if short else [])
            + [text + "\n" for text in sound] + [
            "The models of video (wan14b, wan22, hunyuanvideo, ltx23, minimaxh3) are drawn as one frame, not as a video. MiniMax H3 samples five frames and its first is shown.\n",
            f"Every family was drawn twice: with the tree that was measured first, and again with the commit of the pull request, which differs from it by the mark on the node and the notes on the length of a vector. "
            f"**{again[0]} of {again[1]}** pictures have the pixels of the first run." + (f" They differ in {', '.join(again[2])}, where the same model run twice does not give the same picture." if again[2] else "")
            + " The sounds of acestep, compared by their samples, give the same numbers both times.\n"] + [
            "| family | model, LoRA and sampling | lines | same pixels as its vector | pictures |", "| --- | --- | --- | --- | --- |"] + rows)
pictures += ["\nNot made:\n"] + [f"- {reason}" for reason in not_made]
# every family at a glance: the model without the LoRA and with all of it
per_row, cell = 4, (2 * 256 + 4, 256 + 20)
overview = Image.new("RGB", (per_row * (cell[0] + 12), ((len(pair_of) + per_row - 1) // per_row) * (cell[1] + 8)), "white")
for at, (family, pair) in enumerate(pair_of.items()):
    left, right = pair.crop((0, 16, 512, pair.height)), pair.crop((516, 16, 1028, pair.height))
    x, y = (at % per_row) * (cell[0] + 12), (at // per_row) * (cell[1] + 8)
    ImageDraw.Draw(overview).text((x + 2, y + 4), f"{family}: not applied | whole LoRA", fill="black")
    for column, half in enumerate((left, right)):
        half.thumbnail((256, 256), Image.LANCZOS)
        overview.paste(half, (x + column * 260 + (256 - half.width) // 2, y + 20 + (256 - half.height) // 2))
overview.save(OUT / "pairs.jpg", quality=85)
pictures.insert(4, "![every family: the model without the LoRA and with all of it](pairs.jpg)\n")
(OUT / "pictures.md").write_text("\n".join(pictures) + "\n")
(OUT / "README.md").write_text("\n".join([
    "# Evidence for the named weights of LoRA Block Weight (ComfyUI-Inspire-Pack)\n",
    "| file | what it shows |", "| --- | --- |",
    "| [measured.md](measured.md) | The roles the pack reads on each base model, every line against a second reading of the grammar (`oracle.py`, `differential.py`), and the lines on real weights (`real_weights.py`). |",
    f"| [pictures.md](pictures.md) | {all_lines} lines on {len(rows) - len(sound)} model families of pictures and {len(sound)} of sound, each against its own `populated_vector`, with a picture of the model without the LoRA. A folder for each family holds its sheet, its table and `record.json`. `pictures.py` made them. |",
    "| `manifest.tsv`, `more*.tsv`, `fetch.sh` | The files fetched from Hugging Face for this, with size and sha256. |",
    "| `civitai-characters.tsv`, `fetch_civitai.sh` | The character LoRAs fetched from Civitai, with the id of the version, size and sha256. |",
    "| `civitai-measure.tsv`, `fetch_civitai_to.sh` | The LoRAs fetched from Civitai for the models that had no real LoRA file in the measurements, with the id of the version, size and sha256. The two files of YuE2 are `yue2_1980s_eurodisco_*.safetensors` of `jamespetts/yue2-1980s-eurodisco-lora` on Hugging Face. |",
    "\nComfyUI 0.46.0. Structure and weights on the CPU, pictures on an RTX 4080."]) + "\n")
for file in ("oracle.py", "common.py", "differential.py", "real_weights.py", "pictures.py", "catalog.py", "plan.json", "proof.sh", "queue.sh", "lora_fit.py", "order.py", "stacks.py", "block0.py", "evidence.py", "check.sh", "runner.sh", "civitai_characters.py", "sound_compare.py"):
    shutil.copy(HERE / file, OUT / file)
for file in sorted((HERE.parent / "models").glob("more*.tsv")) + [HERE.parent / "models" / name for name in ("manifest.tsv", "fetch.sh", "make_manifest.py", "civitai-characters.tsv", "fetch_civitai.sh", "civitai-measure.tsv", "fetch_civitai_to.sh")]:
    shutil.copy(file, OUT / file.name)
# the home folder of this machine is not part of the evidence
(OUT / "proof.sh").write_text((OUT / "proof.sh").read_text().replace(str(Path.home()), "$HOME"))
print(total, worst, measured, same_lines, all_lines, len(rows), again)
