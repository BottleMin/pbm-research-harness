"""Build synthetic examples in an output directory. No research results."""
import sys,json
from pathlib import Path
import numpy as np
from PIL import Image
from render import render

from tempfile import TemporaryDirectory
output=Path(sys.argv[1])
work=TemporaryDirectory()
d=Path(work.name)
d.mkdir(exist_ok=True,parents=True)
def run(name,spec):
    spec["note"]="Synthetic demonstration only"
    path=d/(name+".json")
    path.write_text(json.dumps(spec,indent=2))
    render(path,output/name)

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

# Same input series across two visual treatments.
x=[0,1,2,3,4,5,6,7,8]
lines=[dict(name=n,x=x,y=y) for n,y in zip(["Small","Medium","Large"],[
    [72,56,47,41,38,36,35,34,33],[69,46,35,29,26,25,24,23,22],[65,37,25,21,18,16,15,14,13]])]
for key in ("scaling","schedule"):
    run(key,dict(style=key,size="single",order=["Small","Medium","Large"],
                 panels=[dict(kind="line",xlabel="Training steps (×100k)",ylabel="FID",series=lines)]))
run("signed",dict(style="signed",size="single",panels=[dict(kind="delta",
    xlabel="AP difference (pp)",ylabel="",labels=["Cable","Tile","Screw","Wood","Leather","Metal","Pill","Bottle"],
    series=[dict(name="Difference",y=[-6.5,-4.1,-1.8,-.4,1.3,2.7,4.4,6.9])])]))
masks=[]
for i,r in enumerate(rows):
    im=r["cells"][0]
    cells=[im]+[dict(image=im,mask=f"s{i}_{k}.npy",threshold=.45) for k in range(3)]
    masks.append(dict(cells=cells))
run("mask",dict(style="mask",columns=["Image","GT","Baseline","Ours"],rows=masks))
strip=[]
for i in range(2):
    frames=[]
    for j in range(7):
        base=np.asarray(Image.open(f"{d}/input{i}.png"),dtype=float)
        a=j/6
        out=(1-a)*base+a*np.random.default_rng(j).normal(127,42,base.shape)
        fname=f"frame{i}-{j}.png"
        Image.fromarray(out.clip(0,255).astype("uint8")).save(d/fname)
        frames.append(fname)
    strip.append(dict(cells=frames))
run("strip",dict(style="strip",columns=list("1234567"),rows=strip))

work.cleanup()
