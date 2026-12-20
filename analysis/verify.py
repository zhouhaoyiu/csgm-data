from pathlib import Path
import hashlib,json
import numpy as np
import pandas as pd
if not __debug__:raise RuntimeError('Use Python with assertions enabled')
P=Path(__file__).resolve().parents[1]
for name,h in json.loads((P/'checksums.json').read_text()).items():
    if hashlib.sha256((P/name).read_bytes()).hexdigest()!=h:raise ValueError(f'Checksum mismatch: {name}')
data=P/'display_data'
fr=P/'events'
nums=[]
def close(a,b):
 d=np.abs(np.asarray(a,dtype=float)-np.asarray(b,dtype=float))
 assert np.isfinite(d).all() and d.max()<1e-11
 nums.extend(d.ravel())
def read(t):return pd.read_csv(data/(t+'.csv'))
for file in ('peak','interval','warning'):
 u=pd.read_csv(fr/(('alert' if file=='warning' else file)+'_events.csv.gz'))
 t=read(file).set_index(['arm','group' if file!='warning' else 'budget'])
 for ix,g in u.groupby(['arm','group']+(['budget'] if file=='warning' else [])):
  arm,group=ix[:2]
  assert g.event.nunique()==len(g)==(226 if group=='strong' else 1437)
  if file!='warning':
   assert g.records.sum()==(2640 if group=='strong' else 30953)
   for c in set(t)&set(g): close(g[c].mean(),t.loc[ix,c])
  else:
   for c in (['early','miss','withdraw','first','sustain'] if group=='strong' else ['fp','dwell']):
    close(g[c].mean(),t.loc[(arm,ix[2]),c])
 for z in read(file+'_paired').itertuples():
  v=z.group if file!='warning' else z.budget
  close(t.loc[(z.model,v),z.metric]-t.loc[(z.against,v),z.metric],z.delta)
for f in ['tail_tests','joint_tests','split_tests']:
 t=read(f)
 if set(('value','control','delta'))<=set(t):close(t.value-t.control,t.delta)
peak=read('peak').set_index(['arm','group']).MAE
warning=read('warning').set_index(['arm','budget'])
for b in [.01,.02]:
 for f in ['fp','miss','early']: close(warning.loc['Standard',b][f],warning.loc['Previous',b][f])
news=[round((1-peak['CSGM',g]/peak['RF400',g])*100,1) for g in ['strong','weak']]+[round((1-peak['F','strong']/peak['Growth','strong'])*100,1),round(100*(warning.loc['Standard',.02].sustain-warning.loc['Previous',.02].sustain),2)]

assert news==[5.1,3.2,2.2,1.5]
assert (read('compute').changed_flags==0).all()
r=pd.read_csv(P/'metadata'/'development_records.csv.gz',dtype={'event':str})
assert not r.duplicated(['event','station']).any()
assert np.array_equal((3.17*r.log10_pga+3*r.log10_pgv+4.36>=0).astype(int),r.higher)
q=r.loc[r.scored==1]
assert (len(q),q.event.nunique(),q.higher.sum())==(33593,1438,2640)
assert ((r[['fold_1','fold_2','fold_3']]=='evaluation').sum(axis=1)==1).all()
for fold in (1,2,3):
    c='fold_'+str(fold)
    assert r.groupby('event')[c].nunique().eq(1).all()
    for row in read('roles').query('fold==@fold-1').itertuples():
        v=r[r[c]==row.role]
        if row.role=='evaluation':v=v[v.scored==1]
        assert (len(v),v.event.nunique(),v.higher.sum())==(row.n,row.events,row.strong)
u=pd.read_csv(fr/'peak_events.csv.gz',dtype={'event':str})
for gr,part in [('strong',q[q.higher==1]),('weak',q[q.higher==0])]:
    sizes=part.groupby('event').size().to_dict()
    for _,tab in u[u.group==gr].groupby('arm'):
        assert dict(zip(tab.event,tab.records))==sizes
print(len(nums),'summary comparisons passed. Maximum absolute discrepancy',max(nums))
print('Scored records',len(q),'in',q.event.nunique(),'earthquakes')
print('Relative reductions in absolute log error, full vs direct RF (%)',list(map(float,news[:2])))
print('Higher intensity, residual vs increment target (%)',news[2])
print('Sustained early warning difference at the 2% target (percentage points)',news[3])
