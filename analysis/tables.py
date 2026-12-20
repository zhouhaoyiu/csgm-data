"""Generate table bodies from tabulated measurements. Only round after aggregation."""
import pandas as pd
from pathlib import Path
p=Path(__file__).resolve().parents[1]
zh=(p/'LANGUAGE.txt').read_text().strip()=='zh'
def t(a,b):return b if zh else a
def read(k):return pd.read_csv(p/'display_data'/(k+'.csv'))
def fmt(x,d=4):return ('%.*f'%(d,x)).replace('-','−')
def pct(x):return fmt(100*x,2)
def ci(x):return '['+fmt(x.lo)+', '+fmt(x.hi)+']'
def row(*v):return ' & '.join(map(str,v))+r' \\'
def tab(key,ls):(p/'tables'/(key+'.tex')).write_text('\n'.join(ls)+'\n')
q=read('roles');ls=[]
for f,u in q.groupby('fold'):
 ls.append(row(int(f)+1,*[f'{x.events:,} / {x.n:,}' for x in u.itertuples()],u.iloc[-1].events_strong,u.iloc[-1].strong))
tab('split',ls)
q=read('peak').set_index(['arm','group']);pr=read('peak_paired').query('metric=="MAE" and model=="CSGM"').set_index(['against','group'])
arms=['Base','RF400','SVR','LGB','TCN','ATT','Growth','F','CSGM']
names=dict(Base=t('Base RF','基础 RF'),RF400='RF400',SVR='SVR',LGB='LightGBM',TCN='TCN',ATT='Transformer',Growth=t('Two-stage increment','两阶段增量'),F=t('Residual RF','残差 RF'),CSGM='CSGM')
ls=[]
for k in arms:
 if k in ['Growth','CSGM']:ls.append(r'\midrule')
 v=[]
 for g in ['strong','weak']:
  x=q.loc[k,g];v.extend([fmt(x.MAE_PGA),fmt(x.MAE_PGV),fmt(x.MAE),ci(pr.loc[k,g]) if k!='CSGM' else '—'])
 ls.append(row(names[k],*v,pct(q.loc[k,'strong'].half)))
tab('peak',ls)
ls=[]
for k,n in [('F_free',t('Residual, unbounded','残差，不设下限')),('F',names['F']),('P',t('All states','全分布调整')),('L',t('Local only','仅局部调整')),('T',t('Memory only','仅时间混合')),('R',t('Memory with reset','仅混合与重置')),('PT',t('All + memory','全分布＋混合')),('PR',t('All + reset','全分布＋重置')),('LT',t('Local + memory','局部＋混合')),('CSGM',t('Local + reset (CSGM)','局部＋重置（CSGM）'))]:
 a=q.loc[k,'strong'];b=q.loc[k,'weak']
 ls.append(row(n,fmt(a.MAE),fmt(b.MAE),fmt(a.bias),fmt(b.bias)))
tab('ablate',ls)
u=read('specialists').query('time=="pooled"').set_index(['method','group']);ls=[]
for ver in ['p','t']:
 if ver=='t':ls.append(r'\midrule')
 for k,n in [('vit','ViT'),('hdl','HDL-Net'),('svm','SVM-PGV'),('pd',r'\var{P}\sbs{d}')]:
  v=[]
  for g in ['strong','weak']:
   x=u.loc[k+'_'+ver,g];v.extend([f'{x.records:,}',fmt(x.method_mae),fmt(x.csgm_mae),ci(x)])
  ls.append(row(t('Pick','初至') if ver=='p' else t('Trigger','触发'),n,x.peak,*v))
tab('window',ls)
u=read('interval').set_index(['arm','group']);ls=[]
for k in ['RF400','SVR','LGB','TCN','ATT','F','CSGM','F_unprojected','F_native','LR_native','CSGM_native']:
 if k=='F_unprojected':ls.append(r'\midrule')
 v=[]
 for g in ['strong','weak']:
  x=u.loc[k,g];v.extend([pct(x.coverage),pct(x.strict),pct(x.joint),fmt(x.width),fmt(x.IS95)])
 ls.append(row({**names,'F_unprojected':t('Before projection','投影前'),'F_native':t('Projected residuals','残差投影后'),'LR_native':t('Before upper adjustment','上限调整前'),'CSGM_native':t('Full CSGM','完整 CSGM')}[k],*v))
tab('interval',ls)
u=read('warning').set_index(['budget','arm']);ls=[]
for b in [.01,.02]:
 if b>.01:ls.append(r'\midrule')
 for k in ['shared_RF400','shared_SVR','shared_LGB','shared_TCN','shared_ATT','shared_F','shared_CSGM','Onset','Previous','Standard']:
  n=names[k[7:]] if k.startswith('shared_') else dict(Onset=t('No continuation','不续报'),Previous=t('Binary continuation','二分类续报'),Standard=t('Full CSGM','完整 CSGM'))[k]
  if k=='Onset':ls.append(r'\addlinespace[2pt]')
  x=u.loc[b,k];ls.append(row(str(round(100*b))+r'\%',n,*[pct(x[kk]) for kk in ['early','sustain','first','withdraw','miss','fp','pooled_fp']],fmt(x.perfp,2)))
tab('alert',ls)
u=read('latency').query('time=="all"').set_index('method');h=read('compute').set_index('method');ls=[]
for k in ['RF400','SVR','LGB','TCN','ATT','F','CSGM']:
 x=u.loc[k];y=h.loc[k]
 ls.append(row(names[k],fmt(y.load_ms,1),fmt(y.head_weights_MiB,2),fmt(y.rsspeak,1),fmt(x.head_ms50,2),fmt(x.head_ms95,2),fmt(x.total_ms50,2),fmt(x.total_ms95,2),fmt(x.total_ms99,2),fmt(x.throughput,2)))
tab('cost',ls)
u=read('peak_errors').set_index(['panel','method']);ls=[]
for k,n in [('rf',names['Base']),('single',names['F']),('multi',t('With neighbors','加入邻台')),('plum',t('PLUM-like','类 PLUM'))]:
 v=[]
 for g in ['development','nied','jma']:
  x=u.loc[g,k];v.extend([fmt((x[m+'_PGA_MAE']+x[m+'_PGV_MAE'])/2,3) for m in ['strong','weak']])
 ls.append(row(n,*v))
tab('transfer',ls)
