import pandas as pd,numpy as np,json
from pathlib import Path
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score,silhouette_score,mean_absolute_error
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestRegressor
from scipy.sparse import csr_matrix
d=pd.read_pickle('clean.pkl')
s=d[d.value>0]
c=s.dropna(subset=['customer']).copy()
r=dict(net=d.value.sum(),gross=s.value.sum(),credit=-d.loc[d.value<0,'value'].sum(),orders=s.invoice.nunique(),buyers=c.customer.nunique(),anonymous=s.loc[s.customer.isna(),'value'].sum())
r['monthly']={k:[g.value.sum(),g.loc[g.value>0,'invoice'].nunique()] for k,g in d.groupby('month')}
r['countries']=d.groupby('country').value.sum().nlargest(8).to_dict()
r['top']=s.groupby('product').value.sum().nlargest(8).to_dict()
def rfm(t,days=None):
    sub=c[c.date<t]
    if days:sub=sub[sub.date>=t-pd.Timedelta(days=days)]
    a=sub.groupby('customer').agg(last=('date','max'),F=('invoice','nunique'),M=('value','sum'))
    a['R']=(t-a.pop('last').dt.normalize()).dt.days
    return a[['R','F','M']]
a=rfm(pd.Timestamp('2011-12-10'))
r['repeat']=int((a.F>1).sum())
r['inactive']={str(i):int(a.R.ge(i).sum()) for i in [60,90,120,180]}
r['sleep']=int(((a.R>=90)&(a.F>=3)).sum())
r['top10']=a.M.nlargest(int(np.ceil(len(a)/10))).sum()/a.M.sum()
x=StandardScaler().fit_transform(np.log1p(a))
r['tests']={}
for k in range(2,7):
    z=KMeans(n_clusters=k,n_init=20,random_state=42).fit_predict(x)
    w=KMeans(n_clusters=k,n_init=10,random_state=7).fit_predict(x)
    r['tests'][k]=[silhouette_score(x,z,sample_size=2500,random_state=42),adjusted_rand_score(z,w)]
    if k==4:a['group']=z
r['clusters']=sorted([[len(g),*g[['R','F','M']].median().tolist(),g.M.sum()/a.M.sum(),g.R.ge(90).mean()] for _,g in a.groupby('group')],key=lambda t:-t[3])
# Cohorts stop at the last complete month.
u=c[c.month<'2011-12'][['customer','month']].drop_duplicates().copy()
u['cohort']=u.groupby('customer').month.transform('min')
r['cohorts']={}
for k,g in u.groupby('cohort'):
    size=g.customer.nunique()
    r['cohorts'][k]=[size]+[g.month.eq(str(m)).sum()/size if str(m)<'2011-12' else None for m in [pd.Period(k,'M')+j for j in (1,2,3,6,12)]]
# Fixed horizon revenue proxy. No targeting or individual scores exported.
def windows(t):
    x=rfm(t,365)
    y=d[(d.date>=t)&(d.date<t+pd.Timedelta(days=90))].groupby('customer').value.sum().reindex(x.index,fill_value=0)
    return x,y
tr,y=windows(pd.Timestamp('2011-03-01'))
te,v=windows(pd.Timestamp('2011-09-01'))
p=RandomForestRegressor(n_estimators=250,min_samples_leaf=15,random_state=42,n_jobs=2).fit(np.log1p(tr),y).predict(np.log1p(te))
r['future']=[len(tr),len(te),v.sum(),p.sum(),mean_absolute_error(v,te.M*90/365),mean_absolute_error(v,p),v.iloc[np.argsort(-p)[:int(np.ceil(len(v)*.1))]].sum()/v.sum(),mean_absolute_error(v,np.full(len(v),y.median()))]
# Binary baskets. Use frequent items, then validate the selected rules out of time.
def basket(part,items=None):
    b=part[['invoice','sku']].drop_duplicates()
    N=b.invoice.nunique()
    if items is None:items=b.sku.value_counts().head(400).index
    b=b[b.sku.isin(items)]
    mat=csr_matrix((np.ones(len(b),dtype=np.int32),(pd.factorize(b.invoice)[0],items.get_indexer(b.sku))),shape=(N,len(items)))
    return N,items,(mat.T@mat).toarray()
N,items,m=basket(s[s.date<'2011-09-01'])
T,_,h=basket(s[s.date>='2011-09-01'],items)
names=s.dropna(subset=['product']).groupby('sku')['product'].last()
rules=[]
for i,j in zip(*np.where(m>=100)):
    if i>=j:continue
    if m[i,i]>m[j,j]:i,j=j,i
    rules.append([m[i,j]*N/m[i,i]/m[j,j],i,j])
r['pairs']=[]
for lift,i,j in sorted(rules,reverse=True)[:6]:
    r['pairs'].append([names[items[i]],names[items[j]],m[i,j],m[i,j]/N,m[i,j]/m[i,i],lift,h[i,j],h[i,j]/h[i,i] if h[i,i] else None,h[i,j]*T/h[i,i]/h[j,j] if h[i,i]*h[j,j] else None])
r['baskets']=[N,T]
assert N+T==r['orders'] and sum(g[0] for g in r['clusters'])==r['buyers']
assert abs(r['gross']-r['credit']-r['net'])<.01 and len(r['pairs'])==6
Path('results.json').write_text(json.dumps(r,default=lambda v:v.item(),ensure_ascii=False,allow_nan=False,indent=2))
