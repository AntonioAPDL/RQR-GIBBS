"""Endpoint shift diagnostics in response and local probability units."""
from pathlib import Path
import csv
import argparse
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter

HERE = Path(__file__).resolve().parent
INK, SEA, RUST, GREY = "#152F46", "#007F78", "#C05926", "#5E7082"
plt.rcParams.update({"axes.spines.top":False, "axes.spines.right":False,
                     "axes.spines.left":False, "axes.edgecolor":"#B3C3CA",
                     "axes.labelcolor":INK, "axes.titlecolor":INK, "text.color":INK,
                     "xtick.color":GREY, "ytick.color":GREY, "font.size":10,
                     "svg.fonttype":"none","svg.hashsalt":"stage8","font.family":"DejaVu Sans"})

def plot(path):
    rows = list(csv.DictReader((HERE/'shifts.csv').open()))
    fig,axs = plt.subplots(2,3,figsize=(11,6.5))
    fig.subplots_adjust(left=.075,right=.98,top=.83,bottom=.10,hspace=.9,wspace=.27)
    top = [('G',INK,'o','Original G'), ('M',SEA,'s','Compensated M'),
           ('weak',RUST,'^','Decreasing precision')]
    bottom = [('L',INK,'o','Lower endpoint'), ('U',SEA,'s','Upper endpoint')]
    for i,(law,title) in enumerate([('Normal','Normal'),('EXP','Exponential'),('LN','Lognormal')]):
        def data(arm,field):
            return np.array([float(r[field]) for r in rows if r['law']==law and r['arm']==arm])
        x = np.arange(5)
        ax = axs[0,i]
        ax.set_title(title,pad=10,fontsize=11,fontweight='bold')
        for arm,c,m,_ in top:
            y = data(arm,'root_max_mean')
            ax.plot(x,y,color=c,marker=m,ms=4,lw=1.6)
        if i == 0:
            ax.set_yscale('symlog',linthresh=.0001)
        else:
            ax.set_yscale('log')
        ax.yaxis.set_major_formatter(FuncFormatter(lambda y,_:f'{y:g}'))
        ax = axs[1,i]
        arm = 'shift' if i==0 else 'root'
        for side,c,m,_ in bottom:
            y = data(arm,side+'_f_mean')
            e = data(arm,side+'_f_se')
            ax.errorbar(x,y,yerr=2*e,color=c,marker=m,ms=4,lw=1.6,capsize=3)
        ax.axhline(data(arm,'f_limit')[0],color=RUST,ls='--',lw=1.4)
        for ax in axs[:,i]:
            ax.grid(axis='y',color="#DCE6EB",lw=.7)
            ax.set_axisbelow(True)
            ax.set_xticks(x,['500','2k','8k','32k','128k'])
            ax.tick_params(axis='both',which='both',length=0,pad=6)
            ax.margins(x=.06,y=.17)
    for y,t,entries in [(.965,'A    Mean maximum endpoint change, multiplied by √n',top),
                        (.485,'B    Signed shift at precision √n / 8, multiplied by √n and endpoint density',bottom)]:
        fig.text(.045,y,t,fontsize=13,fontweight='bold',va='top')
        handles = [Line2D([],[],marker=m,color=c,label=label,ms=4,lw=1.6) for _,c,m,label in entries]
        if entries == bottom:
            handles.append(Line2D([],[],color=RUST,label='Theoretical limit',ls='--',lw=1.4))
        fig.legend(handles=handles,ncol=3,frameon=False,loc='upper left',
                   bbox_to_anchor=(.036,y-.037),handlelength=2.6,columnspacing=2.2)
    fig.text(.525,.013,'Sample size',ha='center',fontsize=10.5)
    fig.savefig(path,metadata={'Date':None} if path.suffix=='.svg' else {})
    plt.close(fig)
    if path.suffix=='.svg':
        path.write_text('\n'.join(line.rstrip() for line in path.read_text().splitlines())+'\n')

if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('file',type=Path,nargs='?',default=HERE/'shifts.svg')
    plot(p.parse_args().file)
