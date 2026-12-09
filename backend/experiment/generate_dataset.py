"""Generate CelLab question-answer data from the Deliverable 2 Grid engine.

Question: How many cells of type X exist after N iterations?
Automaton: Brian's Brain, using the same rules as the existing React preset.
"""
import argparse
import json
from pathlib import Path
import sys

import numpy as np

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
from engine.grid import Grid  # noqa: E402

RULES = {
    "states": [0, 1, 2],
    "neighborhood": "moore",
    "transitions": [
        {"from": 0, "neighbor_state": 1, "condition": "==", "count": 2, "to": 1},
        {"from": 1, "to": 2},
        {"from": 2, "to": 0},
    ],
}


def count_after_n(grid, n, cell_type):
    """Use exactly the existing Grid simulation to answer the chosen question."""
    if n < 0 or cell_type not in RULES["states"]:
        raise ValueError("Invalid N or cell type")
    end, _ = Grid([row[:] for row in grid]).simulate(RULES, n, False)
    return sum(value == cell_type for row in end for value in row)


def generate(out_path, worlds=750, size=8, max_n=4, seed=42):
    """Create train/test-independent worlds with target type and N variations."""
    if worlds < 5 or size < 3 or max_n < 1:
        raise ValueError("worlds>=5, size>=3 and max_n>=1 required")
    rng = np.random.default_rng(seed)
    rows = []
    for world_id in range(worlds):
        # Sample several occupancies to represent sparse and dense configurations.
        probs = rng.dirichlet([1.5, 1.2, 1.0])
        initial = rng.choice(3, size=(size, size), p=probs).astype(int).tolist()
        for n in range(1, max_n + 1):
            end, _ = Grid([row[:] for row in initial]).simulate(RULES, n, False)
            for x in RULES["states"]:
                rows.append({
                    "world_id": world_id,
                    "initial_grid": initial,
                    "N": n,
                    "cell_type": x,
                    "answer": sum(c == x for row in end for c in row),
                })
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps({
        "question": "How many cells of type X exist after N iterations?",
        "automaton": "BriansBrain",
        "rules": RULES,
        "seed": seed,
        "size": size,
        "max_n": max_n,
        "examples": rows,
    }, separators=(",", ":")), encoding="utf-8")
    return len(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=str(Path(__file__).parent / "artifacts" / "count_dataset.json"))
    parser.add_argument("--worlds", type=int, default=750)
    parser.add_argument("--size", type=int, default=8)
    parser.add_argument("--max-n", type=int, default=4)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    print(f"Generated {generate(args.output,args.worlds,args.size,args.max_n,args.seed)} examples")
