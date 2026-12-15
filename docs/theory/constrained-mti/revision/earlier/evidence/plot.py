import pandas as pd, numpy as np, matplotlib.pyplot as plt
plt.rcParams.update({'font.size':9,'text.color':'#182e42','axes.labelcolor':'#182e42','xtick.color':'#496174','ytick.color':'#496174','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'pdf.fonttype':42})
fig,ax=plt.subplots(figsize=(6.1,2.65))
x=pd.read_csv('curves.csv').query("c==.9")
for law,title,color in [('normal','Normal','#586c7e'),('two_piece_normal_1_12','Two-piece normal','#4176ad'),('beta18','Beta(1,8)','#008579'),('gamma05','Gamma(0.5)','#b77f13'),('lognormal_sd150','Lognormal(1.50)','#ab4327')]:
 t=x[x.law==law];ax.plot(t.eps,100*(1-t.width/t.width.iloc[0]),'o-',color=color,label=title,ms=4)
ax.grid(axis='y',alpha=.25);ax.set_xlabel('Allowed absolute displacement (population SD)');ax.set_ylabel('Width saved vs MPI (%)');ax.legend(loc='center left',bbox_to_anchor=(1,.5),frameon=False);fig.tight_layout(pad=.4);fig.savefig('frontier.pdf')
