"""Regenerate the four figures from the supplied data or a replication."""
import csv
import json
from pathlib import Path
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from quanterpoint.score import pair
from quanterpoint.sound import dry, SR

BASE = Path(sys.argv[1]) if len(sys.argv)>1 else Path('results')
DEST = Path('paper/figures')
DEST.mkdir(parents=True, exist_ok=True)
ink, teal, ochre, slate = '#172c40', '#08776f', '#b64c29', '#596980'
plt.rcParams.update({'font.size':8.6,'font.family':'DejaVu Sans','axes.labelcolor':ink,
                     'axes.spines.top':False, 'axes.spines.right':False,
                     'axes.edgecolor':'#c7d0d5','xtick.color':slate,'ytick.color':slate,
                     'text.color':ink,'pdf.fonttype':42,'axes.titleweight':'bold',
                     'axes.titlelocation':'left', 'axes.titlesize':9.2,
                     'axes.grid':True,'grid.color':'#e0e5e9', 'axes.axisbelow':True,
                     'grid.linewidth':.6,'xtick.major.size':0, 'ytick.major.size':0})


def save(fig, name):
    fig.savefig(DEST/(name+'.png'), dpi=330, bbox_inches='tight',pad_inches=.05)
    fig.savefig(DEST/(name+'.pdf'), bbox_inches='tight',pad_inches=.05,metadata={'CreationDate':None})
    plt.close(fig)


def dataset(name):
    with open(BASE/(name+'.csv'),encoding='utf-8') as f:
        return list(csv.DictReader(f))


def roll():
    rows = json.loads(Path('examples/Quanterpoint_ABC.json').read_text(encoding='utf-8'))['rows']
    fig,ax=plt.subplots(1,3,figsize=(6.55,1.66),sharey=True)
    for i,axis in enumerate(ax):
        for j,r in enumerate(rows[i*16:i*16+8]):
            for n in pair(r['root'],r['step'],r['outcome']):
                axis.broken_barh([(j+n.start,n.duration)], (n.midi-0.77,1.54),
                                facecolors=[(ochre,teal)[n.voice]])
        axis.set(xlim=(0,8),ylim=(47,81),xticks=[0,2,4,6,8],yticks=[50,57,62,69,74])
        axis.set_title(['A    C = +1','B    C = 0','C    C = −1'][i], pad=7)
        axis.set_yticklabels(['D3','A3','D4','A4','D5'])
        axis.spines[['left','bottom']].set_visible(False)
    fig.subplots_adjust(wspace=.14)
    fig.text(.51,-.08,'Slot within each excerpt',ha='center')
    save(fig,'score')


def waves():
    fig,ax=plt.subplots(2,2,figsize=(6.55,2.1),sharex=True,sharey=True)
    for k,axis in enumerate(ax.flat):
        x=dry(50,7,k)
        rms=np.sqrt(np.mean(x.reshape(100,-1)**2,axis=1))
        axis.fill_between(np.arange(100)*5+2.5,rms,alpha=.89,color=teal if k in (0,3) else ochre,linewidth=0)
        axis.set(xlim=(0,500),ylim=(0,.35),xticks=[0,125,250,375,500],yticks=[0,.15,.3])
        axis.text(.95,.83,format(k,'02b'),ha='right',va='top',weight='bold',transform=axis.transAxes)
    fig.text(.51,-.037,'Time in slot (ms)',ha='center')
    fig.text(.015,.5,'RMS amplitude',rotation=90,ha='center',va='center')
    fig.subplots_adjust(hspace=.14,wspace=.10)
    save(fig,'waveforms')


def curve():
    rows=dataset('by_level')
    fig,(ax,bx)=plt.subplots(1,2,figsize=(6.55,2.5),sharey=True)
    for axis in (ax,bx):
        axis.set(xlim=(-1.08,1.08),ylim=(-1.13,1.18),xticks=[-1,-.5,0,.5,1],
                 yticks=[-1,-.5,0,.5,1], xlabel='Target coupling C')
        axis.plot([-1,1],[-1,1],ls='--',c=slate,lw=.9)
    ax.set_ylabel('Estimated coupling')
    ax.set_title('A    Full map, familiar steps')
    bx.set_title('B    Unseen steps')
    for axis,case,col,lab in [(ax,'full-test-clean',teal,'Mixed'),(bx,'full-transfer-clean',ochre,'Mixed'),
                               (bx,'lag-transfer-clean',teal,'Lag')]:
        v=[r for r in rows if r['case']==case]
        x,mean,obs,lo,hi=([float(r[k]) for r in v] for k in ['c','expectation','observed','p025','p975'])
        if axis==ax:
            axis.fill_between(x,lo,hi,color=teal,alpha=.15,linewidth=0)
        axis.plot(x,mean,color=col,lw=1.6,label=lab)
        axis.plot(x,obs,'o',color=col,mec='white',mew=.45,ms=4.8)
    bx.legend(loc='upper left',frameon=False,fontsize=8)
    fig.subplots_adjust(wspace=.12)
    save(fig,'response')


def stress():
    items=dataset('summary')
    rows={r['case']:float(r['rmse']) for r in items}
    fig,ax=plt.subplots(figsize=(6.55,2.36))
    groups=['test-clean','transfer-clean','range-clean','test-quiet','test-late','test-echo']
    for i,(tag,label,col,mark) in enumerate(zip(['full','env','lag'],['Mixed','Envelope','Lag'],[ink,ochre,teal],['o','^','s'])):
        a=np.array([rows[tag+'-'+g] for g in groups])
        ax.scatter(np.arange(len(groups))+.16*(i-1),a,marker=mark,color=col,s=33,label=label,zorder=4)
    ax.axhline(.645497,color=slate,ls='--',lw=.8)
    ax.text(5.38,.695,'zero estimate',ha='right',va='bottom',fontsize=7.6,color=slate)
    ax.set_yscale('log')
    ax.set_yticks([.1,.2,.4,.8,1.6,3.2], ['0.1','0.2','0.4','0.8','1.6','3.2'])
    ax.minorticks_off()
    ax.set(xlim=(-.48,5.48),ylim=(.084,4.0),xticks=np.arange(6), ylabel='Exact RMSE (log scale)')
    ax.set_xticklabels(['Clean','Steps','Range','Half gain','+40 ms','Echo'])
    ax.legend(loc='upper left',ncol=3,fontsize=8,framealpha=1,facecolor='white',edgecolor='white',
              handletextpad=.3,columnspacing=.8)
    ax.grid(axis='x',visible=False)
    save(fig,'stress')



def echoes():
    data=dataset('reflections')
    fig,axes=plt.subplots(1,2,figsize=(6.55,2.4),sharey=True)
    for axis,g in zip(axes,(.20,.45)):
        axis.axvline(105,color=slate,ls=':',lw=.95)
        for tag,col,label,ls in [('mixed',ink,'Mixed','-'),('env',ochre,'Envelope','--'),('lag',teal,'Lag','-.')]:
            values=[r for r in data if r['probe']==tag and float(r['gain'])==g]
            axis.plot([int(r['delay_ms']) for r in values],[float(r['rmse']) for r in values],
                      c=col,label=label,lw=1.5,ls=ls)
        axis.set(xlim=(0,180),ylim=(.05,.92),xticks=[0,45,90,135,180],
                 yticks=[.1,.3,.5,.7,.9],xlabel='Reflection delay (ms)')
        axis.set_title(f'Reflection gain {g:.2f}')
    axes[0].set_ylabel('Exact RMSE')
    axes[0].legend(loc='upper left',frameon=False,fontsize=8,ncol=1)
    fig.subplots_adjust(wspace=.12)
    save(fig,'reflections')


if __name__ == '__main__':
    roll()
    waves()
    curve()
    stress()
    echoes()
