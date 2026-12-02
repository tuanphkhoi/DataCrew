import sys, json
from pathlib import Path
import numpy as np, pandas as pd
root = Path(sys.argv[1]); out = Path(sys.argv[2]); meta = json.load(open(root/'models/metadata.json'))
df = pd.read_csv(root/'data/bds_hcm_du_lieu_sach_tuan3.csv')
rows = [[r.area_name, float(r.area_m2), int(r.bedrooms), int(r.price_vnd)] for r in df.itertuples()]
json.dump({'file': 'bds_hcm_du_lieu_sach_tuan3.csv', 'sources': sorted(df.source.unique().tolist()), 'rows': rows}, open(out/'dataset.json','w'), ensure_ascii=False, separators=(',',':'))
t = pd.read_csv(sys.argv[3])
base = meta['baseline_median_train_vnd']
def m(y,p):
    return dict(maeVnd=float(np.mean(np.abs(y-p))), rmseVnd=float(np.sqrt(np.mean((y-p)**2))), r2=float(1-np.sum((y-p)**2)/np.sum((y-y.mean())**2)))
tm = meta['test_metrics']
samples = [dict(id=i+1, area=float(r.area_m2), bedrooms=int(r.bedrooms), district=r.area_name, actualVnd=int(r.price_vnd), predictedVnd=int(round(r.pred))) for i,r in enumerate(t.itertuples())]
ev = dict(model=meta['model_name'], modelVersion=meta['model_version'], trainRows=meta['train_rows'], validationRows=meta['validation_rows'], testRows=meta['test_rows'],
  split='ngẫu nhiên 70/15/15, random_state=42', note=meta['note'], createdAt=meta['created_at'],
  metrics=dict(maeVnd=tm['MAE_VND'], rmseVnd=tm['RMSE_VND'], r2=tm['R2']),
  baseline=dict(label='Đoán bằng giá trung vị tập huấn luyện', valueVnd=base, **m(t.price_vnd.to_numpy(float), np.full(len(t), base))),
  meanActualVnd=float(t.price_vnd.mean()), samples=samples)
json.dump(ev, open(out/'evaluation.json','w'), ensure_ascii=False, separators=(',',':'))
print(len(rows), len(samples), ev['baseline'])
