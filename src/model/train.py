import argparse
from datetime import datetime
import json
from pathlib import Path
import platform

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


FEATURES_NUM = ["area_m2", "bedrooms"]
FEATURES_CAT = ["area_name"]
TARGET = "price_vnd"
ID_COL = "listing_id"
SEED = 42


def make_pipeline(model_name, params=None):
    params = params or {}
    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore")),
    ])

    preprocessing = ColumnTransformer([
        ("num", numeric_pipeline, FEATURES_NUM),
        ("cat", categorical_pipeline, FEATURES_CAT),
    ])

    if model_name == "Ridge":
        model = Ridge(alpha=params.get("alpha", 1.0))
    elif model_name == "RandomForest":
        model = RandomForestRegressor(
            n_estimators=params.get("n_estimators", 300),
            max_depth=params.get("max_depth", None),
            min_samples_split=params.get("min_samples_split", 2),
            min_samples_leaf=params.get("min_samples_leaf", 1),
            random_state=SEED,
            n_jobs=-1,
        )
    else:
        raise ValueError("Model không hợp lệ.")

    return Pipeline([
        ("preprocessing", preprocessing),
        ("model", model),
    ])


def calculate_metrics(y_true, y_pred):
    return {
        "MAE_VND": float(mean_absolute_error(y_true, y_pred)),
        "RMSE_VND": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "R2": float(r2_score(y_true, y_pred)),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--data",
        default="data/bds_hcm_du_lieu_sach_tuan3.csv",
        help="Đường dẫn đến file CSV đã làm sạch",
    )
    args = parser.parse_args()

    project_dir = Path(__file__).resolve().parents[2]
    data_path = Path(args.data)
    if not data_path.is_absolute():
        data_path = project_dir / data_path

    models_dir = project_dir / "models"
    reports_dir = project_dir / "reports"
    models_dir.mkdir(exist_ok=True)
    reports_dir.mkdir(exist_ok=True)

    df = pd.read_csv(data_path)

    required = [ID_COL] + FEATURES_NUM + FEATURES_CAT + [TARGET]
    missing_columns = [c for c in required if c not in df.columns]
    if missing_columns:
        raise ValueError(f"Thiếu cột bắt buộc: {missing_columns}")

    df = df[required].copy()
    df = df.dropna(subset=[ID_COL, TARGET])
    df = df.drop_duplicates(subset=[ID_COL]).reset_index(drop=True)

    df["area_m2"] = pd.to_numeric(df["area_m2"], errors="coerce")
    df["bedrooms"] = pd.to_numeric(df["bedrooms"], errors="coerce")
    df[TARGET] = pd.to_numeric(df[TARGET], errors="coerce")
    df = df.dropna(subset=[TARGET])
    df = df[(df["area_m2"] > 0) & (df[TARGET] > 0)].reset_index(drop=True)

    if len(df) < 30:
        raise ValueError("Dữ liệu quá ít để chia train/validation/test.")

    # Chia ngẫu nhiên cố định 70% / 15% / 15% theo seed=42 (khớp data/split_manifest.csv)
    rng = np.random.default_rng(SEED)
    shuffled_indices = rng.permutation(df.index.to_numpy())
    n = len(shuffled_indices)
    n_train = int(n * 0.70)
    n_val = int(n * 0.15)

    train_ids = set(shuffled_indices[:n_train])
    val_ids = set(shuffled_indices[n_train : n_train + n_val])

    split = pd.DataFrame({
        ID_COL: df[ID_COL],
        "split": [
            "train" if i in train_ids else ("validation" if i in val_ids else "test")
            for i in df.index
        ],
    })
    split.to_csv(reports_dir / "split_manifest.csv", index=False)

    train_df = df[df.index.isin(train_ids)].copy()
    val_df = df[df.index.isin(val_ids)].copy()
    test_df = df[~df.index.isin(train_ids | val_ids)].copy()

    X_train, y_train = train_df[FEATURES_NUM + FEATURES_CAT], train_df[TARGET]
    X_val, y_val = val_df[FEATURES_NUM + FEATURES_CAT], val_df[TARGET]
    X_test, y_test = test_df[FEATURES_NUM + FEATURES_CAT], test_df[TARGET]

    # Nạp tham số tốt nhất từ tuning nếu đã có
    tuned_params = {}
    best_params_path = models_dir / "best_params.json"
    if best_params_path.exists():
        bp = json.loads(best_params_path.read_text(encoding="utf-8"))
        if bp.get("best_model") and isinstance(bp.get("best_params"), dict):
            tuned_params[bp["best_model"]] = bp["best_params"]

    baseline_value = float(y_train.median())
    baseline_val_pred = np.full(len(y_val), baseline_value)
    baseline_test_pred = np.full(len(y_test), baseline_value)
    validation_results = [{
        "model": "Baseline_Median",
        **calculate_metrics(y_val, baseline_val_pred),
    }]

    for model_name in ["Ridge", "RandomForest"]:
        pipeline = make_pipeline(model_name, tuned_params.get(model_name))
        pipeline.fit(X_train, y_train)
        val_pred = pipeline.predict(X_val)
        validation_results.append({
            "model": model_name,
            **calculate_metrics(y_val, val_pred),
        })

    validation_df = pd.DataFrame(validation_results)
    validation_df.to_csv(reports_dir / "validation_metrics.csv", index=False)

    best_row = validation_df.sort_values("MAE_VND").iloc[0]
    best_model_name = best_row["model"]
    selected_params = tuned_params.get(best_model_name, {})

    if best_model_name == "Baseline_Median":
        final_model = None
        final_test_pred = baseline_test_pred
    else:
        train_val_df = pd.concat([train_df, val_df], axis=0)
        final_model = make_pipeline(best_model_name, selected_params)
        final_model.fit(
            train_val_df[FEATURES_NUM + FEATURES_CAT],
            train_val_df[TARGET],
        )
        final_test_pred = final_model.predict(X_test)
        joblib.dump(final_model, models_dir / "pipeline.joblib")

    test_metrics = calculate_metrics(y_test, final_test_pred)
    pd.DataFrame([{"model": best_model_name, **test_metrics}]).to_csv(
        reports_dir / "test_metrics.csv", index=False
    )

    prediction_df = test_df[[ID_COL, "area_name", "area_m2", "bedrooms", TARGET]].copy()
    prediction_df["predicted_price_vnd"] = final_test_pred
    prediction_df["absolute_error_vnd"] = (
        prediction_df[TARGET] - prediction_df["predicted_price_vnd"]
    ).abs()
    prediction_df.to_csv(reports_dir / "test_predictions.csv", index=False)

    metadata = {
        "model_name": best_model_name,
        "model_version": "1.1",
        "model_params": selected_params,
        "features_numeric": FEATURES_NUM,
        "features_categorical": FEATURES_CAT,
        "target": TARGET,
        "target_unit": "VND",
        "baseline_median_train_vnd": baseline_value,
        "random_state": SEED,
        "split_ratio": {"train": 0.70, "validation": 0.15, "test": 0.15},
        "row_count_after_basic_checks": int(len(df)),
        "train_rows": int(len(train_df)),
        "validation_rows": int(len(val_df)),
        "test_rows": int(len(test_df)),
        "data_ranges": {
            "area_m2": {"min": float(df["area_m2"].min()), "max": float(df["area_m2"].max())},
            "bedrooms": {"min": int(df["bedrooms"].min()), "max": int(df["bedrooms"].max())},
        },
        "test_metrics": test_metrics,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "python_version": platform.python_version(),
        "scikit_learn_version": sklearn.__version__,
        "data_file": data_path.name,
        "note": "Random split 70/15/15 (seed=42) đồng bộ với data/split_manifest.csv.",
    }
    with open(models_dir / "metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=4)

    print("\nHOÀN THÀNH HUẤN LUYỆN")
    print(f"Mô hình được chọn: {best_model_name} | params={selected_params}")
    print(f"Số dòng: {len(df)} | Train/Val/Test: {len(train_df)}/{len(val_df)}/{len(test_df)}")
    print(f"MAE test: {test_metrics['MAE_VND']:,.0f} VND | RMSE: {test_metrics['RMSE_VND']:,.0f} VND | R2: {test_metrics['R2']:.4f}")


if __name__ == "__main__":
    main()
