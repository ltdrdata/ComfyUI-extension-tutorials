"""The measurements of Stack LoRA Block Weight as tables: python -B summarize.py > MEASURED.md"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
real = json.loads((HERE / "real-stack.json").read_text())
print("## Patches on real base models (CPU)\n")
print("`real_stack.py`. Each base model is built from its real file, two LBW_MODELs are made from real LoRA files and applied as two Apply nodes (the reference), as a stack, and as the stack saved and loaded. "
      "Every patch entry the ways leave on the model and on the text encoder is compared with the reference, in its order. The control is the stack with the strengths of the two LoRAs swapped. "
      "The last two columns are `prev_lbw_model`: Make of the second LoRA on the first, and the second saved alone and read by Load on the first, each against two Apply nodes at one pair of strengths.\n")
print("| base model | LoRA files | patch entries | keys both patch | stack: different | saved and loaded: different | hooks: different | control: different | real weights sampled | largest weight difference, stack / file | control | first LoRA alone | file MB | Make on prev: different | Load on prev: different |")
print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
done = 0
for name, row in real.items():
    if "stack" not in row:
        print(f"| {name} | | | | {row.get('failed') or row.get('not built')} | | | | | | | | |")
        continue
    done += 1
    gaps = row["real weights"]["largest difference from the chain"]
    print(f"| {name} | {2 if row['two files'] else '1, two vectors'} | {row['stack']['entries']} | {row['keys both LoRAs patch']} | {row['stack']['different']} | {row['file']['different']} | "
          f"{row['hooks']['different'] + row['hooks']['different from the file']} of {row['hooks']['hooks']} | {row['control']['different']} | {row['real weights']['sampled']} | "
          f"{gaps['stack']} / {gaps['file']} | {gaps['control']:.3g} | {gaps['first LoRA alone']:.3g} | {row['file MB']}"
          + (" (without the keys Save refuses)" if "not saved as it is" in row else "")
          + " | " + " | ".join(f"{row['prev_lbw_model'][way]['different']} of {row['prev_lbw_model'][way]['entries']}" if way in row["prev_lbw_model"] else "not saved: Save refuses a patch of this LoRA" for way in ("make", "load")) + " |")
print(f"\n{done} base models measured.\n")
print("## Pictures (GPU)\n")
print("`stack_pictures.py`. One run each, seed 123. The pictures of a family differ only in how the two LBW_MODELs reach the model.\n")
print("| family | LoRA 1 (model, clip strength) | LoRA 2 | stack = two Apply nodes | saved and loaded = two Apply nodes | first LoRA alone, mean difference | every sampler ran |")
print("| --- | --- | --- | --- | --- | --- | --- |")
same = total = 0
repeats, makes = {}, {}
for folder in sorted((HERE / "pictures").iterdir()):
    if folder.name.endswith("-repeat"):
        repeats[folder.name[:-len("-repeat")]] = json.loads((folder / "record.json").read_text())
        continue
    if folder.name.endswith("-make"):
        makes[folder.name[:-len("-make")]] = json.loads((folder / "record.json").read_text())
        continue
    record = json.loads((folder / "record.json").read_text()) if (folder / "record.json").exists() else {}
    if "verdict" not in record:
        failed = (HERE / "logs" / f"{folder.name}.log")
        reason = [line for line in failed.read_text().splitlines() if "exception_message" in line or "Error" in line][-1:] if failed.exists() else []
        drawn = [name for name in record if name[:1].isdigit()]
        print(f"| {folder.name} | | | not drawn: {(reason[0][:200] if reason else 'see the log')}. Drawn before it: {', '.join(drawn) or 'nothing'} | | | |")
        continue
    verdict, (first, second), strengths = record["verdict"], record["loras"], record["strengths (model, clip)"]
    total += 1
    same += bool(verdict["stack has the pixels of chain"] and verdict["file has the pixels of chain"] is not False)
    print(f"| {folder.name} | {Path(first).stem} {tuple(strengths[0])} | {Path(second).stem if second != first else 'the same file, second vector'} {tuple(strengths[1])} | {verdict['stack has the pixels of chain']} | "
          f"{'not saved: Save refuses a patch of this LoRA, as for one LoRA' if verdict['file has the pixels of chain'] is None else verdict['file has the pixels of chain']} | {verdict['first LoRA alone and chain']} | {verdict['every sampler ran']} |")
print(f"\nSame pixels three ways in {same} of {total} families drawn.")
print("\nA family without the same pixels was drawn again in repeat mode: after the first picture, two Apply nodes and the stack three times each in turn, then the saved file once. "
      "Nothing but a text the node drops changes between the three.\n")
print("| family | different pictures among the three of two Apply nodes | among the three of the stack | among all seven | pictures the stack or the file shares with two Apply nodes |")
print("| --- | --- | --- | --- | --- |")
for family, record in repeats.items():
    verdict = record["verdict"]
    chain = {record[f"{turn}-chain"]["pixels sha256"] for turn in "abc"}
    shared = sum(record[name]["pixels sha256"] in chain for name in ("a-stack", "b-stack", "c-stack", "d-file"))
    print(f"| {family} | {verdict['among the three of chain']} | {verdict['among the three of stack']} | {verdict['different pictures among the seven']} | {shared} of 4 |")
print("\n`prev_lbw_model` of Make and Load, `stack_pictures.py <family> make`: both LoRAs at one pair of strengths. The reference is two Apply nodes.\n")
print("| family | Make into Make = two Apply nodes | that stack saved and loaded | the second LoRA's file read by Load on the first Make | every sampler ran |")
print("| --- | --- | --- | --- | --- |")
for family, record in makes.items():
    verdict = record.get("verdict")
    print(f"| {family} | {verdict['make has the pixels of even']} | {verdict['file has the pixels of even']} | {verdict['load-on has the pixels of even']} | {verdict['every sampler ran']} |" if verdict else f"| {family} | not finished | | | |")
