"""Synthetic example of a project script. Copy together with paper_style.py."""
import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import paper_style as paper

def main(out, video):
    font=paper.configure(video=video)
    print("Text font:",font)
    fig,axes=plt.subplots(1,2,figsize=(8,4.5) if video else (6.75,2.67))
    fig.subplots_adjust(left=.085,right=.984,bottom=.22 if video else .28,
                        top=.80 if video else .83,wspace=.30)
    x=np.arange(1,9)
    values=np.array([[[68,72,75,76,77,78,79,79],[68,74,78,81,82,83,84,85],
                      [68,77,82,85,88,89,90,91]],
                     [[34,31,28,26,25,24,24,23],[34,29,25,22,21,19,18,17],
                      [34,26,21,17,14,13,12,11]]])
    curves=[]
    for j,ax in enumerate(axes):
        ax.set(xlim=(.8,8.2),xticks=x,xlabel="Number of views",
               ylabel=("Recall (%)","False positive rate (%)")[j],
               ylim=((65,95),(5,40))[j])
        paper.panel(ax,"ab"[j],("Detection","False alarms")[j])
        for i,name in enumerate(["Fixed","Random","Adaptive"]):
            line,=ax.plot(x,values[j,i],label=name,**paper.series(i))
            curves.append((line,values[j,i]))
    fig.legend(*axes[0].get_legend_handles_labels(),loc="upper center",ncol=3,
               bbox_to_anchor=(.5,.93 if video else 1))
    if video:
        fig.text(.5,.95,"Illustrative data",ha="center",va="center",fontsize=9)
        def update(frame):
            n=min(8,1+frame//15)
            for line,y in curves:
                line.set_data(x[:n],y[:n])
        paper.movie(fig,update,range(135),out/"comparison.mp4")
    else:
        paper.save(fig,out/"comparison",("pdf","svg","png"))
    plt.close(fig)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    parser.add_argument("--video",action="store_true")
    main(**vars(parser.parse_args()))
