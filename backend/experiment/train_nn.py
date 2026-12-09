"""NN experiment for the *count type X after N generations* question."""
import argparse
import json
from pathlib import Path

import joblib
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import GroupShuffleSplit
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def encode(examples, max_n):
    """Encode initial grid, N, and requested cell type (not the resulting grid)."""
    vectors = []
    for r in examples:
        grid = np.asarray(r["initial_grid"], dtype=np.int64)
        one_hot_cells = np.eye(3, dtype=np.float32)[grid].reshape(-1)
        n_bits = np.eye(max_n, dtype=np.float32)[r["N"] - 1]
        type_bits = np.eye(3, dtype=np.float32)[r["cell_type"]]
        vectors.append(np.concatenate([one_hot_cells, n_bits, type_bits]))
    return np.asarray(vectors, dtype=np.float32)


def run(input_path, output_dir):
    payload = json.loads(Path(input_path).read_text(encoding="utf-8"))
    rows = payload["examples"]
    X = encode(rows, payload["max_n"])
    y = np.asarray([r["answer"] for r in rows], dtype=np.float32)
    groups = np.asarray([r["world_id"] for r in rows])
    train, test = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42).split(X,y,groups))
    model = make_pipeline(StandardScaler(), MLPRegressor(
        hidden_layer_sizes=(48, 24), activation="relu", solver="adam",
        learning_rate_init=0.001, alpha=0.01, early_stopping=True,
        n_iter_no_change=14, max_iter=160, random_state=42,
        batch_size=128
    ))
    model.fit(X[train], y[train])
    raw_pred = model.predict(X[test])
    pred = np.clip(np.rint(raw_pred), 0, payload["size"]**2).astype(int)
    target = y[test].astype(int)
    # Baseline: predict initial count of the requested type, without applying rules.
    baseline = np.asarray([sum(c == rows[i]["cell_type"] for line in rows[i]["initial_grid"] for c in line) for i in test])
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True,exist_ok=True)
    metrics = {
        "question": payload["question"],
        "automaton": payload["automaton"],
        "dataset_records": len(rows),
        "distinct_worlds": len(np.unique(groups)),
        "train_examples": len(train),
        "test_examples": len(test),
        "train_worlds": len(np.unique(groups[train])),
        "test_worlds": len(np.unique(groups[test])),
        "test_mae_cells": round(float(mean_absolute_error(target,pred)),4),
        "test_rmse_cells": round(float(np.sqrt(mean_squared_error(target,pred))),4),
        "test_exact_count_accuracy": round(float(np.mean(target==pred)),4),
        "baseline_mae_cells": round(float(mean_absolute_error(target,baseline)),4),
        "baseline_exact_count_accuracy": round(float(np.mean(target==baseline)),4),
        "note": "NN predicts the cell count; exact answers in the CelLab API use Grid.simulate, not NN approximations."
    }
    (output_dir/"metrics.json").write_text(json.dumps(metrics,indent=2),encoding="utf-8")
    joblib.dump(model, output_dir/"count_nn.joblib")
    print(json.dumps(metrics,indent=2))
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset",default=str(Path(__file__).parent/"artifacts"/"count_dataset.json"))
    parser.add_argument("--output",default=str(Path(__file__).parent/"artifacts"))
    args = parser.parse_args()
    run(args.dataset,args.output)
