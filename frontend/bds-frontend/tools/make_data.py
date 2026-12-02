import sys, json, warnings
from pathlib import Path
import numpy as np, pandas as pd, joblib
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
root = Path(sys.argv[1])
df = pd.read_csv(root/'data/bds_hcm_du_lieu_sach_tuan3.csv')[['listing_id','area_m2','bedrooms','area_name','price_vnd']]
df = df.dropna(subset=['listing_id','price_vnd']).drop_duplicates('listing_id')
df = df[(df.area_m2>0)&(df.price_vnd>0)]
rng = np.random.default_rng(42); idx = rng.permutation(df.index.to_numpy())
n=len(idx); n_tr=int(n*.7); n_val=int(n*.15)
test = df[df.index.isin(set(idx[n_tr+n_val:]))].copy()
print('n',n,'test',len(test))
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always')
    pipe = joblib.load(root/'models/pipeline.joblib')
    print('load warnings:', [str(x.message)[:120] for x in w])
test['pred'] = pipe.predict(test[['area_m2','bedrooms','area_name']])
m = dict(mae=mean_absolute_error(test.price_vnd,test.pred), rmse=float(np.sqrt(mean_squared_error(test.price_vnd,test.pred))), r2=r2_score(test.price_vnd,test.pred))
print(m); print(json.load(open(root/'models/metadata.json'))['test_metrics'])
test.to_csv(sys.argv[2], index=False)
