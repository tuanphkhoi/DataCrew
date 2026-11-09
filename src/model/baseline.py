import pandas as pd
import numpy as np

# M2 - BASELINE: luôn dự đoán bằng trung vị giá nhà của tập train.
# Chạy: python src/model/baseline.py --data data/bds_hcm_du_lieu_sach_tuan3.csv

import argparse
from pathlib import Path
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

parser = argparse.ArgumentParser()
parser.add_argument("--data", default="data/bds_hcm_du_lieu_sach_tuan3.csv")
args = parser.parse_args()

project_dir = Path(__file__).resolve().parents[2]
data_path = Path(args.data)
if not data_path.is_absolute():
    data_path = project_dir / data_path

df = pd.read_csv(data_path)
df = df.drop_duplicates(subset=["listing_id"])
df = df.dropna(subset=["price_vnd"])

rng = np.random.default_rng(42)
indices = rng.permutation(df.index.to_numpy())
n_train = int(len(indices) * 0.70)
n_val = int(len(indices) * 0.15)

train_idx = indices[:n_train]
test_idx = indices[n_train + n_val:]

median_price = df.loc[train_idx, "price_vnd"].median()
y_test = df.loc[test_idx, "price_vnd"]
y_pred = np.full(len(y_test), median_price)

print("Baseline median price:", f"{median_price:,.0f}", "VND")
print("MAE:", f"{mean_absolute_error(y_test, y_pred):,.0f}", "VND")
print("RMSE:", f"{np.sqrt(mean_squared_error(y_test, y_pred)):,.0f}", "VND")
print("R2:", round(r2_score(y_test, y_pred), 4))