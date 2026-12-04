# Deliverable 3 — Experimental report

## Research question
Can a neural network infer the local transition rule from stored generations of a 2-D cellular automaton and predict the following generation?

## Setup
- Automaton: Conway's Game of Life (2 states, Moore neighborhood, fixed zero boundary).
- Ground truth: verified deterministic simulator.
- Dataset: 160 independent randomly initialized 12×12 worlds, ten stored transitions per world, seed=42; 1,600 `(grid,next_grid)` records.
- Random initial alive-cell density varies uniformly between 0.15 and 0.65 across worlds; when active cells disappear, a new random world is seeded and the transition sequence continues. All transitions remain valid.
- Input features: current 3×3 neighborhood (9 binary values) for each grid cell.
- Label: corresponding cell's next binary state (0/1).
- Model: `MLPClassifier(32,16)`, ReLU, Adam; class-balancing by undersampling the negative class **only for model training**.
- Holdout design: 80% of world IDs for training; 20% for testing; seed=42. The train grid cells are capped at 120,000 before balancing; the test uses all 46,080 grid-cell predictions from 32 held-out worlds.
- Evaluation: accuracy, balanced accuracy, live-cell F1, confusion matrix, exact-next-grid accuracy, naive all-dead baseline.

## Observed results (actual executed experiment)

| Metric | MLP | All-dead baseline |
|---|---:|---:|
| Cell accuracy | 1.0000 | 0.8126 |
| Balanced accuracy | 1.0000 | 0.5000 |
| Live-cell F1 | 1.0000 | 0.0000 |
| Exact next-grid accuracy | 1.0000 (320/320) | not calculated |

Confusion matrix [true 0, true 1] × [pred 0, pred 1]: `[[37444,0],[0,8636]]`.

## Interpretation / limitations

The transition is a fully deterministic function of a 3×3 neighborhood, so a small feedforward network can learn it perfectly for the tested neighborhoods. This is a genuine NN experiment, but it does not demonstrate long-horizon prediction of unknown stochastic or large-neighborhood automata. Strong results on this dataset cannot be generalized to all cellular automata. Different initial distributions, other automata and robustness under repeated rollout would be valuable follow-up experiments.

The web frontend exports the same data shape, but its randomness is not seeded. For reproducible experiments use Python data generation; equivalence is covered by independently matching Life/Brian/Fire rules and tests.

## Reproduce

See commands in `README.md`. The code generates `data/life_generations.json`, `results/life_nn.joblib` and `results/metrics.json`.
