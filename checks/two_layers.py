"""Plot dyadic series and the continuous middle-rank envelope for the paper."""
import os
from pathlib import Path
base = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(base/"tmp"/"mpl"))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter
ink,sea,gold,gray = "#12344D","#076660","#B55820","#536778"
plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":9,
    "mathtext.fontset":"stix", "text.color":ink, "axes.labelcolor":ink,
    "xtick.color":gray, "ytick.color":gray, "pdf.fonttype":42})
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch
fig,(a,b)=plt.subplots(1,2,figsize=(7.1,2.52),gridspec_kw={'width_ratios':[1.14,1]})
fig.subplots_adjust(left=.017,bottom=.2,right=.977,top=.81,wspace=.31)
a.set_axis_off()
a.set(xlim=(0,10),ylim=(0,6))
a.set_title('The first 2b + 1 additions',loc='left',size=10,fontweight='bold',pad=8)
centers=[(1.75,4.7),(8.25,4.7),(5,.94)]
for (x1,y1),(x2,y2),text,c in [(centers[0],centers[1],'matching',ink),(centers[0],centers[2],'all $b$',sea),(centers[1],centers[2],'all $b$',sea)]:
    a.plot([x1,x2],[y1,y2],color=c,lw=1.6,zorder=1)
    x,y=(x1+x2)/2,(y1+y2)/2
    a.text(x,y,text,ha='center',va='center',color=c,fontsize=8,bbox=dict(boxstyle='round,pad=.15',facecolor='white',edgecolor='none'))
for (x,y),title,description,col,bg in zip(centers,['$u$ only','$v$ only','Both letters'],['$b$-clique','$b$-clique','1 word'],[ink,ink,sea],['#EEF3F8','#EEF3F8','#E2F3EF']):
    a.add_patch(FancyBboxPatch((x-1.42,y-.75),2.84,1.5,boxstyle='round,pad=.12,rounding_size=.2',fc=bg,ec=col,lw=.85,zorder=2))
    a.text(x,y+.28,title,ha='center',va='center',color=col,size=8.5,weight='bold')
    a.text(x,y-.32,description,ha='center',va='center',color=col,size=8)
a.text(5,-.69,'Each box represents a vertex class.',ha='center',color=gray,size=7.6)
b.set_title('Gain over signed order',loc='left',size=10,fontweight='bold',pad=8)
b.spines[['left','right','top']].set_visible(False)
b.spines['bottom'].set_color('#B5C4CD')
b.tick_params(length=0,pad=4,labelsize=8)
b.grid(axis='y',color='#DDE6EB',lw=.6)
b.set_axisbelow(True)
x=np.linspace(0,.5,101)
y=np.maximum(0,1-4*x)
b.plot(x,y,color=sea,lw=2)
b.fill_between(x,y,0,color=sea,alpha=.12)
b.plot(.25,0,'o',color=gold,ms=4,clip_on=False)
b.set(xlim=(0,.50),ylim=(0,1.06),xticks=[0,.125,.25,.375,.5],yticks=[0,.25,.5,.75,1],xlabel=r'$q/b$',ylabel=r'Gap divided by $b$')
b.text(.235,.74,r'$(1-4q/b)_+$',color=sea,fontsize=10)
for dest in (base/'evidence'/'two_layers.pdf',base/'tmp'/'signed'/'layers.png'):
    dest.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(dest,dpi=160,metadata={"CreationDate":None,"ModDate":None} if dest.suffix=='.pdf' else {})
