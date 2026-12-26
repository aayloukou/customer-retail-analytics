"""UCI Online Retail II, D. Chen, CC BY 4.0, DOI 10.24432/C5CG6D."""
import pandas as pd, subprocess, zipfile, json, hashlib, io
from pathlib import Path
src='https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip'
subprocess.run(['curl','-fsSL','--retry','3','-o','uci.zip',src],check=True)
q={'source':src,'sha256':hashlib.sha256(Path('uci.zip').read_bytes()).hexdigest()}
with zipfile.ZipFile('uci.zip') as ar:
    sheets=pd.read_excel(io.BytesIO(ar.read(next(k for k in ar.namelist() if k.endswith('.xlsx')))),sheet_name=None,engine='calamine')
d=pd.concat(sheets.values(),ignore_index=True)
print(d.columns,flush=True)
d.columns=['invoice','sku','product','qty','date','price','customer','country']
q['raw']=len(d)
assert len(d)==1067371
for col in ['invoice','sku']:
    d[col]=d[col].astype(str).str.strip().str.upper().str.replace(r'\.0$','',regex=True)
d.date=pd.to_datetime(d.date)
q['missing_id']=int(d.customer.isna().sum())
q['duplicates']=int(d.duplicated().sum())
d=d.drop_duplicates().copy()
q['unique']=len(d)
# Retain merchandise only. Exclude postage, manual entries and inventory adjustments.
sale=d.invoice.str.fullmatch(r'\d+') & d.qty.gt(0)
credit=d.invoice.str.fullmatch(r'C\d+') & d.qty.lt(0)
product=d.sku.str.fullmatch(r'\d{5}[A-Z]*')
d=d.loc[(sale|credit)&product&d.price.gt(0)&d.date.notna()].copy()
d['value']=(d.qty*d.price).round(2)
d['month']=d.date.dt.strftime('%Y-%m')
q.update(kept=len(d),excluded=q['unique']-len(d),sales=int((d.value>0).sum()),credits=int((d.value<0).sum()),anonymous=int(d.customer.isna().sum()),first=str(d.date.min()),last=str(d.date.max()))
assert d.value.ne(0).all()
d.to_pickle('clean.pkl')
print(q)
Path('quality.json').write_text(json.dumps(q,indent=2))
