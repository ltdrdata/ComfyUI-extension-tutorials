"""What a named-weights line of LoRA Block Weight should give, written apart from the Inspire Pack.

This is the reading of the grammar the measurement holds the pack to. It comes from the prototype the proposal was
made with (survey/spec_proto.py) and shares no code with the pack.

    model = {"layout": [(stack, role, count)], "blocks": [(role, stack, number, [weight names])]}
    base, values, notes = named(model, "%default=0, base=1, all2of2=1", presets)

`values[i][k]` is the value of weight k of block i of the LoRA. `notes` holds the kinds of warning, not their words.
"""
import re

ROLES = {"all": ("in", "mid", "out", "double", "single"), "in": ("in",), "mid": ("mid",), "out": ("out",), "double": ("double",), "single": ("single",), "layer": ("single",)}
IDS = {"IN": ("in",), "MID": ("mid",), "OUT": ("out",), "DOUBLE": ("double",), "SINGLE": ("single",), "LAYER": ("single",)}
TARGET = re.compile(r"^([a-z]+|[A-Z]+)(\d+)?(?:-(\d+))?(?:of(\d+))?(?:\.(.+))?$")
NUMBER = re.compile(r"^\d+(\.\d+)?$")
# the text side of a two-stream block, read by hand from the real blocks: FLUX and Lens txt_, SD3 context_block, Qwen-Image and MageFlow txt_ and add_,
# AuraFlow mlpC modC attn.w1*, HiDream *_t, Mochi *_y, Boogu the parts that start with instruct_
TEXT = re.compile(r"txt|context_block|add_|mlpC|modC|attn\.w1|(_t|_y)\.|(^|\.)instruct_")
ELEMENTS = {"cross": ("attn2", "cross_attn"), "self": ("attn1", "self_attn", "self_attention"), "ff": ("ff.", "ff_", "ffn", "mlp", "feed_forward")}


def place(model, block, roles):
    """Where a block stands among the model's blocks with these roles, and how many there are."""
    index = total = 0
    for stack, role, count in model["layout"]:
        if role in roles:
            if stack == block[1]:
                index = total + block[2]
            total += count
    return index, total


def weights_of(block, element):
    """The weights of a block an element picks; None for all of them."""
    if not element:
        return None
    names = block[3]
    if element in ("text", "image"):
        if block[0] != "double":
            return []
        text = [k for k, name in enumerate(names) if TEXT.search(name)]
        return text if element == "text" else [k for k in range(len(names)) if k not in text]
    return [k for k, name in enumerate(names) if any(word in name for word in ELEMENTS.get(element, (element,)))]


def select(model, target, notes):
    """[(block index, weight indices or None, place within the span of the target from 0 to 1)]"""
    match = TARGET.match(target)
    if not match or (match[1] not in ROLES and match[1] not in IDS):
        notes.append("not read")
        return None
    name, first, last, parts, element = match[1], match[2], match[3], match[4], match[5]
    roles = ROLES[name] if name in ROLES else IDS[name]
    blocks = model["blocks"]
    mine = [i for i, block in enumerate(blocks) if block[0] in roles]
    places = {i: place(model, blocks[i], roles) for i in mine}
    if parts:
        first, last, parts = int(first), int(last or first), int(parts)
        picked = [i for i in mine if first <= places[i][0] * parts // places[i][1] + 1 <= last]
        total = places[mine[0]][1] if mine else 1
        inside = [p for p in range(total) if first <= p * parts // total + 1 <= last]
        spans = {i: (places[i][0] - inside[0]) / len(inside) for i in picked}
    elif first is None:
        picked, spans = mine, {i: places[i][0] / places[i][1] for i in mine}
    elif name in IDS:
        first, last = int(first), int(last or first)
        picked = [i for i in mine if first <= places[i][0] <= last]
        spans = {i: (places[i][0] - first) / (last - first + 1) for i in picked}
    else:
        picked = mine[int(first) - 1:int(last or first)]
        spans = {i: at / len(picked) for at, i in enumerate(picked)}
    if not picked:
        notes.append("no block")
    found = [(i, weights_of(blocks[i], element), spans[i]) for i in picked]
    if element and picked and not any(weights for _, weights, _ in found):
        notes.append("no weight")
    return found


def split_items(text):
    items, depth, start = [], 0, 0
    for i, char in enumerate(text):
        depth += (char == "[") - (char == "]")
        if char == "," and depth == 0:
            items.append(text[start:i])
            start = i + 1
    return [item.strip() for item in items + [text[start:]] if item.strip()]


def entries_of(text):
    entries = [entry.split() for entry in text.strip("~[] ").split(",")]
    return entries if all(entry and all(NUMBER.match(v) for v in entry) for entry in entries) else None


def expand(spec, presets, seen=()):
    """The items of a line, with a preset that is itself a % line put in at its place."""
    items = []
    for item in split_items(spec.strip()[1:]):
        value = presets.get(item)
        if "=" not in item and value is not None and value.strip().startswith("%") and item not in seen:
            items += expand(value, presets, seen + (item,))
        else:
            items.append(item)
    return items


def named(model, spec, presets):
    notes, items = [], expand(spec, presets)
    given = {}
    for item in items:
        target, _, value = (part.strip() for part in item.partition("="))
        if target in ("default", "base") and NUMBER.match(value):
            given[target] = float(value)
    default = given.get("default", 1.0)
    blocks = model["blocks"]
    values = [[default] * len(block[3]) for block in blocks]
    start = None
    for item in items:
        target, _, value = (part.strip() for part in item.partition("="))
        if target in ("default", "base") and NUMBER.match(value):
            continue
        if "=" not in item:
            if item not in presets or presets[item].strip().startswith("%"):
                notes.append("not read")
                continue
            # a vector preset as the starting point: by place, the last entry holding
            entries = [[float(v) for v in entry.split()] for entry in presets[item].split(",")]
            start, entries = entries[0][0], entries[1:]
            if len(entries) > len(blocks):
                notes.append("more entries")
            for at in range(len(blocks)):
                entry = entries[min(at, len(entries) - 1)]
                values[at] = [entry[min(k, len(entry) - 1)] for k in range(len(values[at]))]
            continue
        if value.startswith(("[", "~[")):
            entries = entries_of(value) if value.endswith("]") else None
            if entries is None:
                notes.append("not read")
                continue
        elif not NUMBER.match(value):
            notes.append("not read")
            continue
        picked = select(model, target, notes)
        if picked is None:
            continue
        if value.startswith("[") and len(entries) > len(picked) and picked:
            notes.append("more entries")
        for at, (i, weights, span) in enumerate(picked):
            where = range(len(values[i])) if weights is None else weights
            if value.startswith("~["):
                entry = entries[int(span * len(entries))]
            elif value.startswith("["):
                entry = entries[min(at, len(entries) - 1)]
            else:
                entry = [value]
            if len(entry) > len(where) and where:
                notes.append("more values")
            for n, k in enumerate(where):
                values[i][k] = float(entry[min(n, len(entry) - 1)])
    return given.get("base", start if start is not None else default), values, sorted(set(notes))


def vector(model, text):
    """A block vector of numbers: the base, then an entry for each block of the LoRA by place, the last entry holding."""
    entries = [[float(v) for v in entry.split()] for entry in text.split(",")]
    base, entries = entries[0][0], entries[1:]
    values = [[1.0] * len(block[3]) for block in model["blocks"]] if not entries else [
        [entry[min(k, len(entry) - 1)] for k in range(len(block[3]))] for at, block in enumerate(model["blocks"]) for entry in [entries[min(at, len(entries) - 1)]]]
    notes = [] if len(entries) == len(model["blocks"]) else ["length"]
    notes += ["more values"] if any(len(entries[at]) > len(block[3]) for at, block in enumerate(model["blocks"][:len(entries)])) else []
    return base, values, notes


def resolve(model, spec, presets):
    """What the widget text gives: a NAME: prefix dropped, a preset name replaced by its value, then a % line or a vector."""
    text = spec.split(":")[1] if ":" in spec else spec
    text = presets.get(text.strip(), text).strip()
    return named(model, text, presets) if text.startswith("%") else vector(model, text)
