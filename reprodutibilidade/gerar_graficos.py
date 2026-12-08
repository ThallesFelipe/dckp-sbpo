"""Gera os gráficos da Monografia I a partir do CSV original e dos BKS de Wei et al. (2023), Tabelas A.1 e A.2.
Uso: python gerar_graficos.py results_ILS_20260810_151102.csv
Dependências: pandas, numpy, matplotlib. A saída fica em ../Figuras.
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MultipleLocator

root=Path(__file__).resolve().parent
out=root.parent/'Figuras'; out.mkdir(exist_ok=True)
bks=pd.read_csv(root/'bks_wei2023.csv').set_index('instance').bks
runs=pd.read_csv(sys.argv[1],comment='#')
assert len(runs)==500 and runs.instance.nunique()==100
assert runs.groupby('instance').size().eq(5).all() and runs.seed.nunique()==500
assert runs.algorithm.eq('ILS').all() and runs.valid.astype(str).str.lower().eq('true').all()
assert (runs.weight<=runs.capacity).all() and runs.time_ms.eq(1000000).all()
assert set(runs.instance)==set(bks.index)
d=runs.groupby('instance').profit.agg(best='max',mean='mean',sd='std').join(bks)
d['class']=d.index.str.split('I').str[0].astype(int)
d['number']=d.index.str.split('I').str[1].astype(int)
d=d.sort_values(['class','number'])
d['gap_best']=100*(d.bks-d.best)/d.bks
d['gap_mean']=100*(d.bks-d['mean'])/d.bks
d['sd_gap']=100*d.sd/d.bks
c=d.groupby('class')[['gap_best','gap_mean']].mean()
assert round(d.gap_best.mean(),2)==2.72 and round(d.gap_mean.mean(),2)==3.06
assert (d.gap_best<=1).sum()==41 and (d.gap_best<=2).sum()==84
assert (d.gap_best<=0).sum()==0 and (d.sd==0).sum()==12
print('500 execuções; 100 instâncias; médias:',d.gap_best.mean(),d.gap_mean.mean())
print('Classes:\n',c.to_string()); print('4I5:\n',d.loc['4I5']); print('Desvio normalizado máximo:',d.sd_gap.max())
d.to_csv(root/'resumo_por_instancia.csv',float_format='%.9f')
plt.rcParams.update({'font.family':'serif','font.serif':['Liberation Serif','DejaVu Serif'],'font.size':10,'axes.labelsize':11,'xtick.labelsize':10,'ytick.labelsize':10,'legend.fontsize':10,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':0.7,'grid.linewidth':0.5,'grid.alpha':0.6,'savefig.facecolor':'white'})
fmt=FuncFormatter(lambda v,p:f'{v:g}'.replace('.',','))

def save(fig,name):
    fig.savefig(out/(name+'.pdf'),bbox_inches='tight',pad_inches=0.045)
    plt.close(fig)

fig,ax=plt.subplots(figsize=(6.25,3.05),layout='constrained')
x=c.index.to_numpy(); w=.37
ax.bar(x-w/2,c.gap_best,w,label='Gap do melhor lucro',color='#3f4b59',edgecolor='#303030',linewidth=.35,zorder=3)
ax.bar(x+w/2,c.gap_mean,w,label='Gap do lucro médio',color='#eeeeee',edgecolor='#444444',linewidth=.5,hatch='////',zorder=3)
ax.axvline(10.5,color='#777777',linestyle='--',linewidth=.8)
ax.text(5.5,23.1,'Grupo 1',ha='center',va='center'); ax.text(15.5,23.1,'Grupo 2',ha='center',va='center')
ax.set(xlim=(.4,20.6),ylim=(0,24.5),xlabel='Classe (a)',ylabel='Desvio médio (%)',xticks=x)
ax.yaxis.set_major_locator(MultipleLocator(5)); ax.yaxis.set_major_formatter(fmt); ax.grid(axis='y',zorder=0)
ax.legend(loc='upper right',bbox_to_anchor=(1,.92),frameon=False)
ax.annotate('20,58',xy=(4,20.58),xytext=(4,21.3),ha='center',fontsize=9)
save(fig,'gap_por_classe')

fig,ax=plt.subplots(figsize=(6.25,2.9),layout='constrained')
s=np.sort(d.gap_best.to_numpy()); n=len(s)
ax.step(np.r_[0,s,30],np.r_[0,np.arange(1,n+1),100],where='post',color='#303030',linewidth=1.5,zorder=3)
for threshold,count,loc in [(1,41,(3.3,31)),(2,84,(4.8,72))]:
    ax.plot([0,threshold,threshold],[count,count,0],linestyle='--',color='#777777',linewidth=.8,zorder=2)
    ax.scatter([threshold],[count],color='#303030',s=20,zorder=4)
    ax.annotate(f'{count} de 100 (até {threshold}%)',xy=(threshold,count),xytext=loc,arrowprops={'arrowstyle':'-','color':'#666666','lw':.8},fontsize=10)
ax.set(xlim=(0,30),ylim=(0,105),xlabel='Gap do melhor lucro (%)',ylabel='Instâncias acumuladas (%)')
ax.set_xticks([0,1,2,5,10,15,20,25,30]); ax.set_yticks([0,20,40,60,80,100]); ax.grid(axis='y'); ax.xaxis.set_major_formatter(fmt)
save(fig,'gap_distribuicao_acumulada')

fig,ax=plt.subplots(figsize=(6.25,3.05),layout='constrained')
mask=d['class'].eq(4)
ax.scatter(d.loc[~mask,'gap_best'],d.loc[~mask,'sd_gap'],s=17,marker='o',facecolors='none',edgecolors='#555555',linewidth=.85,label='Demais classes (95)',zorder=3)
ax.scatter(d.loc[mask,'gap_best'],d.loc[mask,'sd_gap'],s=25,marker='s',c='#333333',label='Classe 4 (5)',zorder=4)
ax.annotate(r'$4I_5$',xy=(d.loc['4I5','gap_best'],0),xytext=(25.7,.26),arrowprops={'arrowstyle':'-','lw':.8,'color':'#444444'},ha='center',fontsize=11)
ax.set(xlim=(-.6,31),ylim=(-.07,max(1.5,d.sd_gap.max()*1.13)),xlabel='Gap do melhor lucro (%)',ylabel='Desvio-padrão do gap (p.p.)')
ax.set_xticks([0,5,10,15,20,25,30]); ax.yaxis.set_major_formatter(fmt); ax.grid(axis='y'); ax.legend(loc='upper right',frameon=False)
save(fig,'gap_variabilidade')
