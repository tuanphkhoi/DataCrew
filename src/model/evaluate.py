"""M5 - Đánh giá Baseline và mô hình đã chốt (models/pipeline.joblib) trên cùng tập Test.

Chạy từ thư mục gốc repository:
    python src/model/evaluate.py

Xuất đồng bộ:
    reports/metrics.csv
    reports/model_metrics.json
    reports/test_predictions.csv
    reports/error_analysis.md
"""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/bds_hcm_du_lieu_sach_tuan3.csv"
MODEL_PATH = ROOT / "models/pipeline.joblib"
METADATA_PATH = ROOT / "models/metadata.json"
NUM = ["area_m2", "bedrooms"]
CAT = ["area_name"]
TARGET = "price_vnd"
ID = "listing_id"
SEED = 42


def metrics(y_true, y_pred):
    return {
        "MAE_VND": float(mean_absolute_error(y_true, y_pred)),
        "RMSE_VND": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "R2": float(r2_score(y_true, y_pred)),
    }


def main():
    df = pd.read_csv(DATA)
    required = [ID] + NUM + CAT + [TARGET]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Thiếu cột: {missing}")

    df = df[required].copy().dropna(subset=[ID, TARGET])
    df = df.drop_duplicates(subset=[ID]).reset_index(drop=True)
    for col in NUM + [TARGET]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=[TARGET])
    df = df[(df["area_m2"] > 0) & (df[TARGET] > 0)].reset_index(drop=True)

    rng = np.random.default_rng(SEED)
    indices = rng.permutation(df.index.to_numpy())
    n_train = int(len(indices) * 0.70)
    n_val = int(len(indices) * 0.15)
    train_ids = set(indices[:n_train])
    val_ids = set(indices[n_train : n_train + n_val])

    train = df[df.index.isin(train_ids)].copy()
    val = df[df.index.isin(val_ids)].copy()
    test = df[~df.index.isin(train_ids | val_ids)].copy()

    meta = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    model_name = meta.get("model_name", "Ridge")
    model_version = meta.get("model_version", "1.1")
    model = joblib.load(MODEL_PATH)

    X_cols = NUM + CAT
    baseline_val = float(train[TARGET].median())
    baseline_pred = np.full(len(test), baseline_val)
    model_pred = model.predict(test[X_cols])

    rows = []
    for name, pred in [("Baseline_Median", baseline_pred), (model_name, model_pred)]:
        rows.append({
            "model": name,
            **metrics(test[TARGET], pred),
            "test_rows": int(len(test)),
            "split_method": "random 70/15/15, seed=42",
            "target_unit": "VND",
        })
    metrics_df = pd.DataFrame(rows)
    metrics_df.to_csv(ROOT / "reports/metrics.csv", index=False)

    # Xuất reports/model_metrics.json để Backend /model-metrics đọc trực tiếp
    baseline_row = rows[0]
    model_row = rows[1]
    model_metrics_json = {
        "model_name": model_name,
        "model_version": model_version,
        "MAE_VND": model_row["MAE_VND"],
        "RMSE_VND": model_row["RMSE_VND"],
        "R2": model_row["R2"],
        "target_unit": "VND",
        "baseline_median_train_vnd": baseline_val,
        "baseline": baseline_row,
        "models": rows,
        "split_method": "random 70/15/15, seed=42",
        "train_rows": int(len(train)),
        "validation_rows": int(len(val)),
        "test_rows": int(len(test)),
    }
    (ROOT / "reports/model_metrics.json").write_text(
        json.dumps(model_metrics_json, ensure_ascii=False, indent=4),
        encoding="utf-8",
    )

    pred_df = test[[ID, "area_name", "area_m2", "bedrooms", TARGET]].copy()
    pred_df["predicted_price_vnd"] = model_pred
    pred_df["pred"] = model_pred
    pred_df["absolute_error_vnd"] = (pred_df[TARGET] - pred_df["predicted_price_vnd"]).abs()
    pred_df.to_csv(ROOT / "reports/test_predictions.csv", index=False)

    def grouped_error(frame, column, label):
        return (
            frame.groupby(column, dropna=False, observed=False)
            .agg(sample_count=(TARGET, "size"), MAE_VND=("absolute_error_vnd", "mean"))
            .reset_index()
            .rename(columns={column: label})
        )

    by_area = grouped_error(pred_df, "area_name", "area_name")
    by_bedrooms = grouped_error(pred_df, "bedrooms", "bedrooms")
    pred_df["area_group"] = pd.cut(
        pred_df["area_m2"],
        bins=[0, 50, 70, 90, np.inf],
        labels=["<=50 m2", "50-70 m2", "70-90 m2", ">90 m2"],
        include_lowest=True,
    )
    by_area_size = grouped_error(pred_df, "area_group", "area_group")

    # Sửa đúng dấu phần trăm: (model - baseline) / baseline * 100 -> số âm nghĩa là MAE giảm
    mae_change = (model_row["MAE_VND"] - baseline_row["MAE_VND"]) / baseline_row["MAE_VND"] * 100
    lines = [
        "# Phân tích sai số mô hình (SV2)",
        "",
        "## Phạm vi đánh giá",
        "",
        f"- Số mẫu sau kiểm tra: {len(df)}.",
        f"- Train/Validation/Test: {len(train)}/{len(val)}/{len(test)}.",
        "- Chia ngẫu nhiên theo seed=42, tỷ lệ 70/15/15 (đồng bộ với `data/split_manifest.csv`).",
        f"- Baseline và {model_name} được đánh giá trên cùng tập Test.",
        f"- {model_name} được fit trên Train+Validation; tập Test không dùng để chọn tham số.",
        "",
        "## Kết quả so sánh",
        "",
        "| Mô hình | MAE (tỷ VNĐ) | RMSE (tỷ VNĐ) | R² |",
        "|---|---:|---:|---:|",
        f"| Baseline median | {baseline_row['MAE_VND']/1e9:.3f} | {baseline_row['RMSE_VND']/1e9:.3f} | {baseline_row['R2']:.4f} |",
        f"| {model_name} | {model_row['MAE_VND']/1e9:.3f} | {model_row['RMSE_VND']/1e9:.3f} | {model_row['R2']:.4f} |",
        "",
        f"MAE của {model_name} thay đổi **{mae_change:.2f}%** so với Baseline (số âm nghĩa là MAE giảm).",
        "",
        "## Sai số theo nhóm",
        "",
        "### Theo khu vực",
        "",
        "| Khu vực | Số mẫu | MAE (tỷ VNĐ) |",
        "|---|---:|---:|",
    ]
    for _, r in by_area.iterrows():
        lines.append(f"| {r['area_name']} | {int(r['sample_count'])} | {r['MAE_VND']/1e9:.3f} |")
    lines += ["", "### Theo diện tích", "", "| Nhóm diện tích | Số mẫu | MAE (tỷ VNĐ) |", "|---|---:|---:|"]
    for _, r in by_area_size.iterrows():
        lines.append(f"| {r['area_group']} | {int(r['sample_count'])} | {r['MAE_VND']/1e9:.3f} |")
    lines += ["", "### Theo số phòng ngủ", "", "| Số phòng ngủ | Số mẫu | MAE (tỷ VNĐ) |", "|---|---:|---:|"]
    for _, r in by_bedrooms.iterrows():
        lines.append(f"| {int(r['bedrooms'])} | {int(r['sample_count'])} | {r['MAE_VND']/1e9:.3f} |")
    lines += [
        "",
        "## Hạn chế và cách diễn giải",
        "",
        f"- Bộ dữ liệu gồm {len(df)} mẫu với 3 đặc trưng đầu vào: `area_name`, `area_m2`, `bedrooms`.",
        "- Nguồn dữ liệu hiện là `nhatot_fallback_raw` (dữ liệu dự phòng cố định seed=42); cần thay bằng tin đăng thu thập thực tế trước khi triển khai thương mại.",
        "- Giá dự đoán là giá rao bán tham khảo, không phải giá giao dịch đã xác thực.",
        "",
    ]
    (ROOT / "reports/error_analysis.md").write_text("\n".join(lines), encoding="utf-8")
    print("Đã xuất đồng bộ reports/metrics.csv, reports/model_metrics.json, reports/test_predictions.csv và reports/error_analysis.md")
    print(metrics_df.to_string(index=False))


if __name__ == "__main__":
    main()
