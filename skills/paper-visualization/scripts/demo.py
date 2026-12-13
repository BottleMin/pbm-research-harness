"""Build synthetic examples in an output directory. No research results."""
import sys,json
from pathlib import Path
import numpy as np
from PIL import Image
from render import render

d=Path(sys.argv[1])
d.mkdir(exist_ok=True,parents=True)
def run(name,spec):
    spec["note"]="Synthetic demonstration only"
    path=d/(name+".json")
    path.write_text(json.dumps(spec,indent=2))
    render(path,d/name)

names=["Baseline","Ours"]
def panel(kind,title,xlabel,ylabel,series,**more):
    return dict(kind=kind,title=title,xlabel=xlabel,ylabel=ylabel,
        series=[dict(name=n,**v) for n,v in zip(names,series)],**more)

run("quant",dict(order=names,panels=[
    panel("line","View budget","Observations","AUROC (%)",
          [dict(x=[1,2,4,6,8],y=y) for y in [[71,75,80,81,82],[73,80,84,87,89]]]),
    panel("bar","Localization","Category","AP (%)",[dict(y=[54,63,71]),dict(y=[61,64,79])],labels=["Cable","Tile","Wood"]),
    panel("ecdf","Residual change","Matched / source residual","Cumulative fraction",
          [dict(values=[.2,.5,.5,.6,.8,1.1,1.4]),dict(values=[.4,.8,.9,1,1.1,1.2,1.5])],ref=1),
    panel("scatter","Compute trade-off","Latency (ms)","AUROC (%)",
          [dict(x=[5,9,12,19],y=y) for y in [[71,75,79,83],[73,80,82,84]]])]))
rows=[]
y,x=np.mgrid[:144,:192]
for i,(u,v) in enumerate([(69,60),(119,88)]):
    dist=((x-u)/12)**2+((y-v)/6)**2
    bg=135+32*np.cos(x/12+i*y/18)+np.random.default_rng(i).normal(0,5,x.shape)
    rgb=np.stack([bg+12,bg,bg-9],axis=-1)
    rgb[dist<1]*=.45
    im=f"input{i}.png"
    Image.fromarray(rgb.astype('uint8')).save(d/im)
    cells=[im]
    for k,a in enumerate([(dist<1).astype(float),.72*np.exp(-dist/4)+.65*np.exp(-((x-42)**2+(y-95)**2)/350),np.exp(-dist/1.2)]):
        f=f"s{i}_{k}.npy"
        np.save(d/f,a)
        cells.append(dict(map=f))
    rows.append(dict(roi=[u-36,v-18,72,36],cells=cells))
run("qual",dict(columns=["Input","GT (0/1)","Baseline","Ours"],rows=rows,range=[0,1],scale_label="Anomaly score"))
