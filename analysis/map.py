"""Rebuild the station map using a local station-coordinate table. GMT supplies the shoreline and map projection."""
from pathlib import Path
import csv, json, subprocess, io, sys
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt, font_manager
from matplotlib.collections import LineCollection
import numpy as np
PAPER=Path(__file__).resolve().parents[1];DATA=PAPER/'display_data';OUT=PAPER/'figures';OUT.mkdir(exist_ok=True)
font=font_manager.findfont('Times New Roman',fallback_to_default=False)
plt.rcParams.update({'font.family':'Times New Roman','font.size':8.3,'axes.labelsize':9,'axes.linewidth':.65,'xtick.major.size':2.6,'ytick.major.size':2.6,'xtick.major.width':.6,'ytick.major.width':.6,'pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'none','legend.frameon':False,'lines.linewidth':1.2,'axes.unicode_minus':True})
blue='#195575';red='#a14125';green='#397957';ink='#22262a';gray='#879198'
def rows(f):return list(csv.DictReader((DATA/f).open()))
def finish(f,name):
    f.savefig(OUT/(name+'.pdf'),facecolor='white');f.savefig(OUT/(name+'.png'),dpi=300,facecolor='white');plt.close(f)
def tidy(ax):
    ax.spines[['top','right']].set_visible(False);ax.yaxis.grid(True,color='#e1e2e2',lw=.5);ax.set_axisbelow(True)
def label(ax,t):ax.text(.015,.97,t,transform=ax.transAxes,ha='left',va='top',fontweight='bold',fontsize=9)
def mapfig():
    proj=['-R122/148/23/47','-JM10c'];geo=subprocess.run(['gmt','coast',proj[0],'-Di','-M','-W.2p','-A80/1/1'],capture_output=True,text=True,check=True).stdout
    def project(s):
        return subprocess.run(['gmt','mapproject',*proj],input=s,capture_output=True,check=True,text=True).stdout
    def xy(tab):
        ret=project(''.join('%f %f\n'%tuple(q) for q in tab))
        return np.atleast_2d(np.loadtxt(io.StringIO(ret)))[:,:2]
    projected=project(geo);segments=[]
    for b in projected.split('>')[1:]:
        b=b.splitlines()[1:]
        if len(b)>1:segments.append(np.loadtxt(io.StringIO('\n'.join(b)))[:,:2])
    f,ax=plt.subplots(figsize=(3.49,3.27));f.subplots_adjust(left=.135,right=.98,top=.985,bottom=.155)
    ax.add_collection(LineCollection(segments,colors='#8b8f91',linewidths=.35,zorder=2))
    src=list(csv.DictReader(Path(sys.argv[1]).open()))
    expected=rows('../metadata/mapped_sites.csv')
    assert sorted((r['panel'],r['station']) for r in src)==sorted((r['panel'],r['station']) for r in expected), 'Station membership mismatch'
    for name,size,color,mark,fc in [('Development',3,'#a8afb1','.', '#a8afb1'),('NIED',6,blue,'o','none'),('JMA',7,red,'^',red)]:
        rs=[r for r in src if r['panel']==name];p=xy([(float(r['lon']),float(r['lat'])) for r in rs]);ax.scatter(*p.T,s=size,marker=mark,facecolors=fc,edgecolors=color,linewidths=.35 if mark=='o' else .15,alpha=.95,zorder=3,label=name)
    corners=xy([(122,23),(148,47)]);ax.set_xlim(*corners[:,0]);ax.set_ylim(*corners[:,1]);ax.set_aspect('equal',adjustable='box')
    lon=[125,135,145];lat=[25,30,35,40,45];ax.set_xticks(xy([(x,23) for x in lon])[:,0],[f'{x}°E' for x in lon]);ax.set_yticks(xy([(122,y) for y in lat])[:,1],[f'{v}°N' for v in lat]);ax.grid(color='#d9dfe0',lw=.4);ax.set_axisbelow(True)
    ax.legend(loc='upper left',bbox_to_anchor=(.005,.99),fontsize=7.5,markerscale=1.75,labelspacing=.3,handlelength=.85,borderpad=.3,facecolor='white',frameon=True,edgecolor='none',framealpha=.94)
    finish(f,'stations')

if len(sys.argv)!=2:
    raise SystemExit('Pass a local CSV containing panel,station,lat,lon in decimal degrees.')
mapfig()