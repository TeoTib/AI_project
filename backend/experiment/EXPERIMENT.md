# Deliverable 3 — dataset and NN experiment

**Project question:** *How many cells of type X exist after N iterations?*

**Existing automaton:** Brian's Brain, with exactly the `BriansBrain` preset of Deliverable 2. Dataset targets are calculated by `backend/engine/grid.py` and `backend/engine/rules.py`, not by a separate implementation of the rules.

## Dataset

Each record contains `world_id`, `initial_grid`, `N`, `cell_type` and the **exact count** `answer`, obtained by executing `Grid.simulate(rules, N, False)` and counting matching cells in the resulting world. Different initial configurations, iteration counts and cell types are used.

## NN experiment

`MLPRegressor` receives the initial grid, requested N and requested cell type. It predicts one number: the count of that cell type at generation N. Prediction is rounded to an integer and clamped to valid grid counts. There is no input containing the next generation or the answer. Train/test split is by **world_id**, so no initial grid appears in both sets. Report MAE, RMSE, exact-count accuracy and compare against a baseline that predicts the initial count without simulating.

The application's answer uses the simulator's **exact result**. The NN experiment is a separate validation of whether data from the simulator can be used to approximate this specific project question; it must not replace the exact solution.

## Run (from repository root)

```bash
pip install -r backend/requirements.txt
pip install -r backend/experiment/requirements.txt
python backend/experiment/generate_dataset.py
python backend/experiment/train_nn.py
python -m unittest discover -s backend/tests -p 'test_deliverable3.py'
```

Generated files are in `backend/experiment/artifacts/`. `metrics.json` contains the actual measured values from the run. The web app's new count form uses POST `/count-cells`; the previously existing simulation/save/load behavior remains unchanged.

## Measured result (generated with seed=42)

- 750 independent 8x8 initial worlds; N=1..4; X=0,1,2: **9,000 question-answer examples**.
- 600 initial worlds for training, 150 entirely different initial worlds for testing (7,200 / 1,800 examples).
- NN MAE: **4.6311 cells**; RMSE: **6.4199 cells**; exact-count accuracy: **17.06%**.
- Baseline (count cells in the original grid, ignore N) MAE: **20.2256 cells**; exact-count accuracy: **3.28%**.

This is a non-perfect approximation. The NN experiment demonstrates learning from generated CelLab data for the **required question**; application answers are calculated exactly by the simulator. No claim is made that the NN answers every query correctly.
