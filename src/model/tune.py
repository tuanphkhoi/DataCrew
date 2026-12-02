"""M4 - Tim kiem tham so tren tap Validation; KHONG su dung tap Test.

Chay tu thu muc goc repository:
    python src/model/tune.py

Ket qua:
    reports/tuning_results.csv
    models/best_params.json
"""
from pathlib import Path
import json
import time
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/bds_hcm_du_lieu_sach_tuan3.csv"
NUM = ["area_m2", "bedrooms"]
CAT = ["area_name"]
TARGET = "price_vnd"
ID = "listing_id"
SEED = 42


def split_data(df):
    rng = np.random.default_rng(SEED)
    ids = rng.permutation(df.index.to_numpy())
    n_train = int(len(ids) * 0.70)
    n_val = int(len(ids) * 0.15)
    train_ids = ids[:n_train]
    val_ids = ids[n_train:n_train+n_val]
    test_ids = ids[n_train+n_val:]
    return (df.loc[train_ids].copy(), df.loc[val_ids].copy(),
            df.loc[test_ids].copy())


def make_preprocessor():
    numeric = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])
    categorical = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore"))
    ])
    return ColumnTransformer([
        ("num", numeric, NUM),
        ("cat", categorical, CAT)
    ])


def build_model(name, params):
    if name == "Ridge":
        estimator = Ridge(**params)
    else:
        estimator = RandomForestRegressor(
            **params, random_state=SEED, n_jobs=-1
        )
    return Pipeline([
        ("preprocessing", make_preprocessor()),
        ("model", estimator)
    ])


def main():
    df = pd.read_csv(DATA)
    required = [ID] + NUM + CAT + [TARGET]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Thieu cot: {missing}")
    df = df[required].copy().dropna(subset=[ID, TARGET])
    df = df.drop_duplicates(subset=[ID])
    for col in NUM + [TARGET]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=[TARGET])
    df = df[(df["area_m2"] > 0) & (df[TARGET] > 0)]
    train_df, val_df, _test_df = split_data(df)
    X_train, y_train = train_df[NUM+CAT], train_df[TARGET]
    X_val, y_val = val_df[NUM+CAT], val_df[TARGET]

    configs = []
    for alpha in [0.01, 0.1, 1.0, 10.0, 100.0]:
        configs.append(("Ridge", {"alpha": alpha}))
    for n_estimators in [200, 300]:
        for max_depth in [None, 10]:
            for min_samples_leaf in [1, 3]:
                configs.append(("RandomForest", {
                    "n_estimators": n_estimators,
                    "max_depth": max_depth,
                    "min_samples_split": 2,
                    "min_samples_leaf": min_samples_leaf
                }))

    rows = []
    best = None
    for name, params in configs:
        started = time.perf_counter()
        model = build_model(name, params)
        model.fit(X_train, y_train)
        pred = model.predict(X_val)
        elapsed = time.perf_counter() - started
        row = {
            "model": name,
            "params": json.dumps(params, ensure_ascii=False, sort_keys=True),
            "MAE_VND": float(mean_absolute_error(y_val, pred)),
            "RMSE_VND": float(np.sqrt(mean_squared_error(y_val, pred))),
            "R2": float(r2_score(y_val, pred)),
            "fit_predict_seconds": round(elapsed, 4)
        }
        rows.append(row)
        if best is None or row["MAE_VND"] < best["MAE_VND"]:
            best = {**row, "params_dict": params}

    results = pd.DataFrame(rows).sort_values("MAE_VND")
    results.to_csv(ROOT/"reports/tuning_results.csv", index=False)
    best_output = {
        "selection_metric": "MAE_VND on validation",
        "test_used_for_selection": False,
        "seed": SEED,
        "train_rows": int(len(train_df)),
        "validation_rows": int(len(val_df)),
        "best_model": best["model"],
        "best_params": best["params_dict"],
        "validation_metrics": {
            "MAE_VND": best["MAE_VND"],
            "RMSE_VND": best["RMSE_VND"],
            "R2": best["R2"]
        },
        "note": "Chi la ket qua tim kiem tham so tren validation. Chua tu dong thay doi models/pipeline.joblib hoac danh gia lai Test."
    }
    with open(ROOT/"models/best_params.json", "w", encoding="utf-8") as f:
        json.dump(best_output, f, ensure_ascii=False, indent=4)
    print("Da luu reports/tuning_results.csv va models/best_params.json")
    print("Best:", best_output["best_model"], best_output["best_params"])
    print("Validation MAE:", f"{best['MAE_VND']:,.0f} VND")


if __name__ == "__main__":
    main()
