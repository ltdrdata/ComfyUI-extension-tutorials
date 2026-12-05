"""The sounds of a family of sound, compared by their samples: python sound_compare.py <out-dir>/<family>

A model of sound run twice with the same weights does not give the same samples to the last bit, so a hash cannot tell that two sounds are the same. The measure here is the
level of the difference of two sounds over the level of the first (RMS over RMS): 0 for the same samples, about 1.4 for two unrelated sounds of the same level.
A line and its own populated_vector count as the same sound below SAME. The numbers go into record.json and pictures.md.
"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile

SAME = 0.01


def write(out):
    out = Path(out)
    record = json.loads((out / "record.json").read_text())
    samples = {file.stem: soundfile.read(file, dtype="float64")[0] for file in sorted((out / "pictures").glob("[0-9]*.flac"))}

    def apart(a, b):
        return float(np.sqrt(((samples[a] - samples[b]) ** 2).mean()) / np.sqrt((samples[a] ** 2).mean()))

    numbers = sorted(name[:2] for name in samples if name.endswith("-line") and name[:2] + "-vector" in samples)
    for n in numbers:
        record[f"{n}-line"]["sound difference from its vector"] = round(apart(f"{n}-line", f"{n}-vector"), 5)
        record[f"{n}-line"]["same sound as its vector"] = record[f"{n}-line"]["sound difference from its vector"] < SAME
    vectors = {n: record[f"{n}-line"]["populated_vector"] for n in numbers}
    others = [apart(f"{a}-line", f"{b}-line") for a in numbers for b in numbers if a < b and vectors[a] != vectors[b]]
    record["sound"] = {"same below": SAME, "largest difference of a line from its own vector": max(record[f"{n}-line"]["sound difference from its vector"] for n in numbers),
                       "the node bypassed against the LoRA off line": round(apart("00-none", "02-line"), 5), "the first sound after loading against the same line again": round(apart("00-cold", "01-line"), 5),
                       "whole LoRA against the node bypassed": round(apart("01-line", "00-none"), 5), "smallest difference between two lines with different vectors": round(min(others), 5)}
    (out / "record.json").write_text(json.dumps(record, indent=1))
    sound = record["sound"]
    lines = [f"# Sounds of named-weight lines: {out.name}\n", record["about"] + " One run each. Only `block_vector` changes.\n",
             "This model run twice with the same weights does not give the same samples to the last bit: the node bypassed and the line `%default=0`, which leave the same model, differ by "
             f"{sound['the node bypassed against the LoRA off line']:.5f}. So sounds are compared by the level of their difference over the level of the sound (RMS over RMS): 0 for the same samples, about 1.4 for two unrelated sounds.\n",
             f"- Every line against its own `populated_vector` given back as `block_vector`: the same sound (below {SAME}) in **{sum(record[f'{n}-line']['same sound as its vector'] for n in numbers)} of {len(numbers)}**, "
             f"the largest difference {sound['largest difference of a line from its own vector']:.5f}.",
             f"- Two lines with different vectors: the smallest difference **{sound['smallest difference between two lines with different vectors']:.5f}**.",
             f"- Whole LoRA against the node bypassed (LoRA not applied): {sound['whole LoRA against the node bypassed']:.5f}.",
             f"- The first sound after the model was loaded against the same line run again: {sound['the first sound after loading against the same line again']:.5f}.",
             f"- The sampler ran for every sound (none came from the cache): **{all(entry['sampler ran'] for entry in record.values() if isinstance(entry, dict) and 'sampler ran' in entry)}**.\n",
             "- Positive prompt (tags): " + record["positive"], "- Negative prompt: " + record["negative"] + "\n",
             "The sheet shows the spectrogram of each line, and below it the difference from the spectrogram of LoRA off. The sounds are in `sound/`.\n", "![sheet](sheet.jpg)\n",
             "| what | block_vector | populated_vector | difference from its vector | difference from LoRA off | difference from whole LoRA |", "| --- | --- | --- | --- | --- | --- |"]
    for n in numbers:
        entry, populated = record[f"{n}-line"], record[f"{n}-line"]["populated_vector"]
        lines.append(f"| {entry['what']} | `{entry['block_vector']}` | `{populated if len(populated) < 150 else populated[:150] + '...'}` | {entry['sound difference from its vector']:.5f} | "
                     f"{apart(f'{n}-line', '02-line'):.5f} | {apart(f'{n}-line', '01-line'):.5f} |")
    (out / "pictures.md").write_text("\n".join(lines) + "\n")
    return sound


if __name__ == "__main__":
    print(json.dumps(write(sys.argv[1]), indent=1))
