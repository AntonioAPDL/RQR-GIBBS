import matplotlib.pyplot as plt, pandas as pd,numpy as np
plt.rcParams.update({'font.size':9,'text.color':'#182e42','axes.labelcolor':'#182e42','xtick.color':'#496174','ytick.color':'#496174','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'pdf.fonttype':42})
x=pd.read_csv('fractional.csv')
fig,axes=plt.subplots(1,2,figsize=(6,2.6),sharey=True)
for ax,key,t in zip(axes,['B18','LN'],['Beta(1,8)','Lognormal, log SD 1.25']):
    ax.axhline(.95,color='#9ba5ae',ls='--');ax.set_title(t,fontsize=10)
    for m,name,col in [('mpi','MPI','#2d6596'),('plain','Empirical constraint','#b24c27'),('inward','Inward adjustment','#007567')]:
        y=x[(x.law==key)&(x.method==m)]
        ax.plot([0,1,2],y.joint,'o-',c=col,lw=1.6,ms=4,label=name)
    ax.set_xticks([0,1,2],[500,1000,2000]);ax.set_xlim(-.15,2.15);ax.set_ylim(.4,1.025);ax.grid(axis='y',alpha=.22)
axes[0].set_ylabel('Joint success');fig.legend(*axes[0].get_legend_handles_labels(),ncol=3,loc='lower center',frameon=False);fig.tight_layout(rect=(0,.09,1,1));fig.savefig('balance.pdf')
