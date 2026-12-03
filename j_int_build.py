"""j_int_build: the switch example with an unlinked ImpactInt, for the recording of its range."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from j_switch import POSITIONS, PROMPT, SIZES
from tutlib import build


def run(ui, proof):
    prompt = dict(PROMPT, **{"8": {"class_type": "ImpactInt", "inputs": {"value": 0}}})
    build(ui, proof, "impactint-range", prompt, dict(POSITIONS, **{"8": (420, 300)}), dict(SIZES, **{"8": (300, 58)}))
