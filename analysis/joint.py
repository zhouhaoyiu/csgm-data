"""Reproduce the joint update figure and the additional comparison tables."""
from pathlib import Path
import pandas as pd,numpy as np,matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
p=Path(__file__).resolve().parents[1];zh=(p/'LANGUAGE.txt').read_text().strip()=='zh'
def tr(a,b):return b if zh else a
def read(a):return pd.read_csv(p/'display_data'/(a+'.csv'))
def fmt(z,n=5):return f'{z:.{n}f}'.replace('-','−')
def ci(r,n=5):return '['+fmt(r.lo,n)+', '+fmt(r.hi,n)+']'
def row(*args):return ' & '.join(args)+r' \\'
def tab(name,ls):(p/'tables'/(name+'.tex')).write_text('\n'.join(ls)+'\n')
a=read('joint_tests');b=read('history_terms');sp=read('split_tests');tail=read('tail_summary')
def pick(arm,ref,metric,grp='all'):
 q=a[(a.name==arm)&(a.ref==ref)&(a.metric==metric)&(a.group==grp)]
 assert len(q)==1
 return q.iloc[0]
family=['F','RF400','ATT'];lab=[tr('Residual RF','残差 RF'),'RF400','Transformer']
rows=[]
for key,name in zip(family,lab):
 for k0,metric in enumerate(['state','exceed']):
  if k0==0 and key!='F':rows.append(r'\midrule')
  v=[name if k0==0 else '',tr('Peak states','达峰状态') if not k0 else tr('Crossing','越限')]
  for ref in ['D','L','ind','fixed','fitted','Q']:
   if ref=='fitted' and k0:v.append('—');continue
   r=pick(key,ref if ref!='Q' else 'L',metric)
   v.append(fmt(r.control if ref!='Q' else r.value,7 if k0 else 5))
  rows.append(row(*v,ci(pick(key,'fixed',metric),7 if k0 else 5)))
tab('depend',rows)
rows=[]
for grp,lab0 in [('strong',tr('Higher','高烈度')),('weak',tr('Lower','低烈度'))]:
 if grp=='weak':rows.append(r'\midrule')
 for num,(key,desc,iv) in enumerate([('frozen','CSGM','frozen'),('split',tr('Separate states','分开建模'),'oldGuard'),('full',tr('Tail classifier','大幅增长分类'),'full')]):
  def v0(kind,metric='Brier',part='pooled',nam=key):
   x=tail[(tail.task==kind)&(tail.group==grp)&(tail.model==nam)&(tail.metric==metric)&(tail.component==part)]
   assert len(x)==1
   return x.value.item()
  rows.append(row(lab0 if not num else '',desc,*[fmt(v0('pending',part=c),4) for c in ['PGA','PGV']],fmt(100*v0('bigIntervals','coverage',nam=iv),2),fmt(v0('allIntervals','IS95',nam=iv),3)))
tab('stress',rows)
fonts=['Times New Roman']+(['SimSun'] if zh else [])
for ff in fonts:fm.findfont(ff,fallback_to_default=False)
mpl.rcParams.update({'font.family':fonts,'font.size':8.5,'axes.titlesize':9,'axes.labelsize':8.6,'axes.linewidth':.55,'xtick.major.size':2.5,'ytick.major.size':2.5,'pdf.fonttype':42,'legend.frameon':False,'axes.unicode_minus':True,'axes.spines.top':False,'axes.spines.right':False})
teal='#006859';slate='#4353a1';rust='#af5319'
fig,axs=plt.subplots(1,2,figsize=(7.13,2.44),gridspec_kw={'width_ratios':[1.08,1]})
fig.subplots_adjust(left=.102 if not zh else .093,right=.975,top=.747,bottom=.205,wspace=.31)
for i,ax in enumerate(axs):
 ax.set_axisbelow(True);ax.grid(axis='x',color='#d8dee1',lw=.6);ax.axvline(0,lw=.8,color='#333b43')
 ax.set_ylim(-.48,2.48);ax.set_yticks([2,1,0],lab if not i else [])
 ax.tick_params(axis='y',length=0)
for j,(gp,clr,mk,tag) in enumerate([('strong',teal,'o',tr('Higher intensity','高烈度组')),('weak',slate,'s',tr('Lower intensity','低烈度组'))]):
 for i,n in enumerate(family):
  r=pick(n,'D','MAE',gp)
  axs[0].errorbar(r.delta*1000,2-i+.115*(1-2*j),xerr=[[(r.delta-r.lo)*1000],[(r.hi-r.delta)*1000]],ls='none',color=clr,fmt=mk,markersize=4.1,mfc='white',capsize=2.1,elinewidth=1.1,label=tag if not i else None)
axs[0].set_xlim(-4.45,.18);axs[0].set_xticks(range(-4,1));axs[0].set_xlabel(tr('Change in log MAE (×1000)','平均绝对对数误差变化 (×1000)'))
axs[0].set_title(tr('(a)  Full update minus base forecast','(a)  完整更新减去基础预测'),loc='left',pad=28)
axs[0].legend(loc='lower center',bbox_to_anchor=(.51,1.01),ncol=2,borderaxespad=0,handlelength=.95,columnspacing=1,handletextpad=.4,fontsize=8)
for j,(part,col,mk,tag) in enumerate([('used_neither',teal,'o',tr('Neither','均未达峰')),('used_one',slate,'^',tr('One','一项达峰')),('used_both',rust,'s',tr('Both','均已达峰'))]):
 vals=b.query('part==@part & group=="all"').set_index('name').loc[family].delta_Brier_contrib.to_numpy()*1000
 xx=np.arange(2,-1,-1)+.18*(1-j)
 axs[1].hlines(xx,0,vals,lw=1.3,color=col)
 axs[1].plot(vals,xx,linestyle='none',marker=mk,ms=4.25,color=col,label=tag)
axs[1].set_xlim(-3.2,11);axs[1].set_xticks([-2,0,2,4,6,8,10]);axs[1].set_xlabel(tr('Contribution to Brier difference (×1000)','对 Brier 评分差值的贡献 (×1000)'))
axs[1].set_title(tr('(b)  Effect of history by peaks attained','(b)  历史信息的作用按达峰状态分解'),loc='left',pad=28)
axs[1].legend(loc='lower center',bbox_to_anchor=(.45,1.01),ncol=3,borderaxespad=0,handlelength=.85,columnspacing=1,handletextpad=.32,fontsize=8)
fig.savefig(p/'figures/joint.pdf',facecolor='white');plt.close(fig)
