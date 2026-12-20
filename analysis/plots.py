"""Run from either source package. All series are event means or explicitly labeled single records."""
from pathlib import Path
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt,font_manager
p=Path(__file__).resolve().parents[1];zh=(p/'LANGUAGE.txt').read_text().strip()=='zh'
def tr(a,b):return b if zh else a
def read(name):return pd.read_csv(p/'display_data'/(name+'.csv'))
fonts=['Times New Roman']+(['SimSun'] if zh else [])
for ff in fonts:font_manager.findfont(ff,fallback_to_default=False)
plt.rcParams.update({'font.family':fonts,'font.size':8.4,'axes.titlesize':9,'axes.labelsize':8.7,'axes.linewidth':.6,'xtick.major.size':2.5,'ytick.major.size':2.5,'xtick.major.width':.6,'ytick.major.width':.6,'pdf.fonttype':42,'legend.frameon':False,'lines.linewidth':1.2,'axes.unicode_minus':True})
cs='#006859';att='#af5319';rf='#526777';f='#4353a1';black='#25282a';gray='#778289'
xx=np.arange(6);time=(1,2,3,5,10,20);lab=tr('Time after trigger (s)','触发后时间 (s)');gr=[tr('Higher intensity','高烈度组'),tr('Lower intensity','低烈度组')]
def style(a,clock=True):
 a.spines[['top','right']].set_visible(False);a.set_axisbelow(True);a.yaxis.grid(color='#dee3e6',lw=.48)
 if clock:a.set_xticks(xx,time);a.set_xlim(-.23,5.23);a.set_xlabel(lab)
def save(fig,name):
 fig.savefig(p/'figures'/(name+'.pdf'),facecolor='white');plt.close(fig)
def row(top=.78,sz=2.55,left=.083):
 fig,ax=plt.subplots(1,2,figsize=(7.13,sz));fig.subplots_adjust(left=left,right=.982,top=top,bottom=.204,wspace=.29)
 for i,a in enumerate(ax):style(a);a.set_title(['(a) ','(b) '][i]+gr[i],loc='left',pad=4)
 return fig,ax
def legend(fig,a,n=4,y=1):
 fig.legend(*a.get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.52,y),ncols=n,columnspacing=1.55,handlelength=2.0,handletextpad=.48,fontsize=8.3)
def line(a,y,design):
 title,c,m,l=design;a.plot(xx,y,ls=l,marker=m,color=c,lw=1.25,label=title,ms=4,mfc=c if c==cs else 'white',mew=.9)
def vertical(a,d,colour,j=0,lab=None,m='o',s=1):
 v=d.delta.to_numpy()*s;a.errorbar(xx+j,v,yerr=np.array([v-d.lo.to_numpy()*s,d.hi.to_numpy()*s-v]),label=lab,capsize=2,lw=.95,marker=m,ms=3.6,color=colour,mfc='white' if colour!=cs else cs,ls='none')
fig,ax=plt.subplots(2,2,figsize=(7.13,3.80),sharex=True);fig.subplots_adjust(left=.1,right=.978,top=.855,bottom=.124,wspace=.23,hspace=.16)
cur=read('peak_by_time');diff=read('peak_by_time_paired')
for i,g in enumerate(['strong','weak']):
 a,b=ax[:,i];style(a);style(b);a.set_xlabel('');a.set_title(['(a) ','(b) '][i]+gr[i],loc='left')
 for name,title,c,m,ls in [('RF400','RF400',rf,'s',':'),('TCN','TCN',f,'^','-.'),('ATT','Transformer',att,'D','--'),('CSGM','CSGM',cs,'o','-')]:
  line(a,cur[(cur.group==g)&(cur.arm==name)].groupby('time').MAE.mean(),(title,c,m,ls))
 a.set_ylim(bottom=0)
 b.axhline(0,color=black,lw=.65)
 for name,c,j,m in [('ATT',att,.09,'D'),('RF400',rf,-.09,'s')]:
  vertical(b,diff[(diff.group==g)&(diff.against==name)&(diff.target=='joint')].sort_values('time'),c,j,m=m,s=1000)
 b.text(.03,.92,['(c)','(d)'][i],transform=b.transAxes,va='top')
ax[0,0].set_ylabel(tr('Mean absolute log error','平均绝对对数误差'));ax[1,0].set_ylabel(tr('Difference (×0.001)','误差差值 (×0.001)'));legend(fig,ax[0,0]);save(fig,'errors')
fig,ax=row();d=read('paired');d=d[d.peak==3]
for arm,n,c,m,l in [('obs',tr('Running peaks','已测峰值'),gray,'s','--'),('CSGM','CSGM',cs,'o','-')]:
 v=d[d.arm==arm];line(ax[0],v['rank']*100,(n,c,m,l))
ax[0].set_ylabel(tr('Correct ordering (%)','排序正确率 (%)'));ax[0].set_title(tr('(a) Station pairs','(a) 台站对排序'),loc='left')
ax[1].axhline(0,color=black,lw=.7);vertical(ax[1],v,cs,s=100)
ax[1].set_title(tr('(b) CSGM minus running peaks','(b) CSGM 与已测峰值之差'),loc='left');ax[1].set_ylabel(tr('Difference (pp)','差值 (百分点)'));legend(fig,ax[0],2);save(fig,'pairs')
fig,ax=plt.subplots(2,2,figsize=(7.13,3.77),sharex=True,sharey='row');fig.subplots_adjust(left=.09,right=.98,top=.855,bottom=.127,wspace=.12,hspace=.13)
d=read('envelopes')
for i in range(2):
 a,b=ax[:,i];style(a);style(b);a.set_xlabel('');a.set_title(['(a) ','(b) '][i]+gr[i],loc='left')
 a.axhline(95,lw=.7,color=black,ls=':')
 for name,title,c,m,l in [('ATT',tr('Transformer, common','Transformer 共用区间'),att,'D','--'),('CSGM',tr('CSGM, common','CSGM 共用区间'),rf,'s',':'),('LR_native',tr('Before upper adjustment','上限调整前'),f,'^','-.'),('CSGM_native',tr('CSGM, full','完整 CSGM'),cs,'o','-')]:
  u=d[(d.group==i+1)&(d.arm==name)].sort_values('time')
  line(a,u.coverage*100,(title,c,m,l));line(b,u.width,(title,c,m,l))
 b.text(.88,.92,['(c)','(d)'][i],transform=b.transAxes,va='top');a.set_ylim(top=101);b.set_ylim(bottom=0)
ax[0,0].set_ylabel(tr('Coverage (%)','覆盖率 (%)'));ax[1,0].set_ylabel(tr('Width (log units)','区间宽度 (对数单位)'));legend(fig,ax[0,0]);save(fig,'intervals')
d=read('warning_paired');names=['noPackets','noPhase','noExtra','noPhaseFactor','noTime','equalFuture']
labs=tr(['No packet features','No phase features','No other waveform inputs','No P-wave factor','No time scaling','No later discount'],['去掉分包特征','去掉震相特征','去掉其余物理量','去掉 P 波系数','去掉时长缩放','去掉远期折减'])
fig,ax=plt.subplots(1,2,figsize=(7.13,2.89),sharey=True);fig.subplots_adjust(left=.209,right=.98,top=.79,bottom=.19,wspace=.1)
for i,a in enumerate(ax):
 style(a,False);a.axvline(0,color=black,lw=.7)
 for k,c,m,h in [(.01,f,'s',-.128),(.02,cs,'o',.128)]:
  v=d[(d.budget==k)&(d.model=='Standard')&(d.metric==['sustain','withdraw'][i])].set_index('against').loc[names]
  a.errorbar(v.delta*100,np.arange(6)[::-1]+h,xerr=np.array([v.delta-v.lo,v.hi-v.delta])*100,label=tr('%d%% budget','%d%% 误报预算')%(k*100),color=c,ls='none',marker=m,ms=3.7,capsize=1.8,lw=.92,mfc='white' if k==.01 else c)
 a.set_yticks(range(6),labs[::-1]);a.set_xlabel(tr('Full minus ablated (pp)','完整方案减消融方案 (百分点)'));a.set_title([tr('(a) Sustained early alerts','(a) 提前且持续报警'),tr('(b) Withdrawals','(b) 报警回落')][i],loc='left');a.set_ylim(-.5,5.5)
legend(fig,ax[0],2);save(fig,'renewal')
d=read('cases')
fig,ax=plt.subplots(2,2,figsize=(7.13,3.78),sharex=True);fig.subplots_adjust(left=.109,right=.978,top=.825,bottom=.12,wspace=.32,hspace=.46)
for i,st in enumerate(['YMTH06','NIG002']):
 v=d[d.station==st]
 for j,(code,scale,yl) in enumerate([('A',1,'PGA (m/s²)'),('V',1,'PGV (m/s)')]):
  a=ax[j,i];style(a)
  band=a.fill_between(xx,v['lo'+code]*scale,v['hi'+code]*scale,facecolor='#cde5df',alpha=.9,label=tr('95% interval','95% 预测区间'))
  line(a,v['obs'+code]*scale,(tr('Running peak','已测峰值'),rf,'s','--'))
  line(a,v['CSGM'+code]*scale,('CSGM',cs,'o','-'))
  a.axhline(v['final'+code].iat[0]*scale,color=att,label=tr('Final peak','最终峰值'),lw=1.1,ls='-.');a.set_yscale('log')
  from matplotlib.ticker import FuncFormatter
  a.yaxis.set_major_formatter(FuncFormatter(lambda x,p:'%g'%x));a.set_ylabel(yl)
  if j==0:a.set_title(['(a) ','(b) '][i]+st,loc='left');a.set_xlabel('')
  else:a.set_title(['(c) ','(d) '][i]+st,loc='left',pad=3)
legend(fig,ax[0,0]);save(fig,'sequences')
fig,ax=plt.subplots(2,2,figsize=(7.13,3.1),height_ratios=[3,1],sharex=True);fig.subplots_adjust(left=.11,right=.98,top=.812,bottom=.16,wspace=.33,hspace=.15)
for i,st in enumerate(['IWT009','FKSH06']):
 v=d[d.station==st];a,b=ax[:,i];style(a);style(b);a.set_xlabel('')
 for name,th,n,c,m in [('first','on',tr('Onset','起报'),att,'D'),('keep','off',tr('Continuation','续报'),cs,'o')]:
  line(a,v[name],(n,c,m,'-'));a.axhline(v[th].iat[0],ls='--',color=c,lw=.9)
 for k,model,c in [(0,'previous',gray),(1,'standard',cs)]:
  b.scatter(xx,[k]*6,marker='s',s=38,edgecolors=c,facecolors=[c if q else 'white' for q in v[model]],linewidths=1)
 b.set_yticks([0,1],tr(['Binary','CSGM'],['二分类','CSGM']));b.set_ylim(-.65,1.65);a.set_ylim(-.03,1.05);a.set_title(['(a) ','(b) '][i]+st,loc='left')
ax[0,0].set_ylabel(tr('Score','分数'));legend(fig,ax[0,0],2);save(fig,'states')
