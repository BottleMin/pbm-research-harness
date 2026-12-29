"""Render quantitative and qualitative research figures from JSON. Python 3.9+."""
import argparse, json, sys
from pathlib import Path
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.patches import Rectangle
import numpy as np
from PIL import Image
import paper_style as paper
from venue_specs import width as venue_width

COLORS = ["#0072B2","#008569","#8356A2","#966700","#4D6472","#B84F8B"]
MARKERS = ["o","s","^","D","v","P"]
LINES = ["-","--","-.",":","--","-."]
def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def array(x):
    a=np.asarray(x,float)
    check(a.ndim==1 and len(a)>0 and np.isfinite(a).all(),"Expected a finite nonempty vector")
    return a

def bounds(v):
    a=array(v)
    check(len(a)==2 and a[0]<a[1],"Expected increasing [min,max]")
    return a

def resolve(c):
    styles=json.loads((Path(__file__).resolve().parents[1]/"assets/styles.json").read_text())
    kinds={p["kind"] for p in c.get("panels",[])}
    if kinds:
        valid={"paper","classic","schedule","scaling","signed"}
    else:
        valid={"paper","mask","strip","classic"}
    key=c.get("style","paper")
    check(key in valid,"Incompatible style")
    if key=="signed":
        check(kinds=={"delta"},"signed requires delta panels")
    style=dict(styles[key])
    override=c.get("design",{})
    check(not set(override).difference(style),"Unknown design field for "+key)
    style.update(override)
    return dict(c,style=key,design=style)

def category_limits(ax,axis,values):
    # Check the drawn rectangles, including group offsets and partial bars at either end.
    limits=bounds(values)
    for bar in ax.patches:
        box=bar.get_bbox()
        low,high=box.intervalx if axis=="x" else box.intervaly
        check(limits[0]<=low+1e-9 and high<=limits[1]+1e-9,f"{axis}lim cuts off a bar")
    return limits

def check_visible_series(ax, kind, curves):
    """Check each data series independently of reference lines and legends."""
    if kind == "scatter":
        for points in ax.collections:
            xy = points.get_offsets()
            inside = ((xy >= ax.viewLim.min) & (xy <= ax.viewLim.max)).all(axis=1)
            check(inside.any(), f"{points.get_label()}: no points within axis limits")
    elif kind in ("line", "roc", "pr", "ecdf"):
        # Matplotlib's intersection test can exclude a line on the upper edge.
        # Extend the display rectangle by a fraction of a pixel, in display units.
        window = ax.bbox.padded(1e-7)
        for line in curves:
            # A zoom may show only the segment between two off-screen samples.
            path = line.get_transform().transform_path(line.get_path())
            check(path.intersects_bbox(window, filled=False),
                  f"{line.get_label()}: no curve within axis limits")

def signed_bars(ax,p,series,d):
    check(len(series)==1 and not p.get("xlog") and not p.get("ylog"),"One signed series on linear axes")
    values=array(series[0]["y"])
    check(len(values)==len(p["labels"]),"Category count mismatch")
    y=np.arange(len(values))
    colors=np.where(values>=0,d["positive"],d["negative"])
    ax.barh(y,values,height=d["bar_height"],color=colors)
    ax.axvline(0,color="#555555",lw=.65)
    ax.set_yticks([])
    ylim=category_limits(ax,"y",p["ylim"]) if "ylim" in p else [-.65,len(y)-.4]
    ax.set_ylim(ylim[::-1])
    extent=max(abs(values)) or 1.
    limits=bounds(p.get("xlim",[-1.25*extent,1.25*extent]))
    check(limits[0]<min(0,min(values)) and limits[1]>max(0,max(values)),"Allow room beyond both bar ends")
    ax.set_xlim(limits)
    ax.set_xlabel(p["xlabel"])
    ax.set_ylabel(p.get("ylabel",""))
    ax.xaxis.set_major_locator(mpl.ticker.MaxNLocator(nbins=6))
    for j,(v,label) in enumerate(zip(values,p["labels"])):
        direction=1 if v>=0 else -1
        for x,t,sign in [(0,label,-direction),(v,format(v,f"+.{d['decimals']}f"),direction)]:
            ax.annotate(t,(x,j),xytext=(sign*3,0),textcoords="offset points",
                        ha="right" if sign<0 else "left",va="center",fontsize=d["font_size"]-.5)

def quantitative(c,w):
    d=c["design"]
    variant=c["style"]
    panels=c["panels"]
    cols=c.get("cols",min(len(panels),2 if w>=5 else 1))
    check(1<=cols<=len(panels) and w/cols>=1.9,"Increase width or reduce cols")
    rows=(len(panels)+cols-1)//cols
    names=list(dict.fromkeys(s["name"] for p in panels for s in p["series"]))
    order=c.get("order",sorted(names))
    if variant=="paper":
        check(len(order)<=len(paper.COLORS),"Split method groups or extend the shared style registry")
    check(set(names)<=set(order) and len(order)==len(set(order)),"Fix method order")
    focus=c.get("highlight","Ours")
    if variant=="paper":
        registry=paper.method_colors(order,focus)
    others=[k for k in order if k!=focus]
    check(len(others)<=6,"Split into panels with fewer methods or extend style registry")
    h=2.08*rows+.38
    if "height_ratio" in d:
        h=w/cols*d["height_ratio"]*rows
    if variant=="signed":
        h=rows*(.78+max(len(p["labels"]) for p in panels)*.19)
    if variant=="paper":
        h=2.43*rows+.30
    fig,axes=plt.subplots(rows,cols,squeeze=False,figsize=(w,c.get("height",h)))
    handles={}
    for j,(ax,p) in enumerate(zip(axes.flat,panels)):
        kind=p["kind"]
        check(kind in ("line","bar","scatter","ecdf","roc","pr","delta"),"Unknown kind")
        series=p["series"]
        check(series and len({s["name"] for s in series})==len(series),"Empty or duplicate series")
        check(kind!="delta" or len(series)==1,"Use one delta series")
        for s in series:
            check(kind=="bar" or "err" not in s,"err applies to bar. Give a line lo, hi and interval")
            check(kind not in ("bar","delta","scatter","ecdf") or not {"lo","hi"} & set(s),"lo and hi apply to line, roc and pr")
        ax.set_axisbelow(True)
        if d:
            for side,spine in ax.spines.items():
                spine.set_visible(d["spines"]=="box" or side in d["spines"].split("+"))
            ax.tick_params(length=d["ticks"],pad=2 if variant=="paper" else 3)
            ax.grid(False)
            if d["grid"]!="none":
                ax.grid(axis=d["grid"],lw=d.get("grid_width",.5),color=d.get("grid_color","#E4E4E4"))
        else:
            ax.grid(axis="x" if kind=="delta" else "y",lw=.45,color="#D8DDE1")
        if variant=="signed":
            signed_bars(ax,p,series,d)
            ax.set_title(p.get("title",""),fontsize=d["font_size"]+.5,pad=4)
            continue
        for k,s in enumerate(series):
            name=s["name"]
            hi=name==focus
            i=others.index(name) if not hi else 0
            color=c.get("colors",{}).get(name,"#D14916" if hi else COLORS[i])
            slot=order.index(name)
            if "palette" in d:
                check(slot<len(d["palette"]),"Extend design.palette to match order")
                color=c.get("colors",{}).get(name,d["palette"][slot])
            if variant=="paper":
                color=c.get("colors",{}).get(name,registry[name])
            style=dict(color=color,label=name)
            if kind=="ecdf":
                a=array(s["values"])
                weight=array(s.get("weights",np.ones(len(a))))
                check(len(weight)==len(a) and (weight>=0).all() and weight.sum()>0,"Invalid ECDF weights")
                x,idx=np.unique(a,return_inverse=True)
                y=np.cumsum(np.bincount(idx,weights=weight))/weight.sum()
                x,y=np.r_[x[0],x],np.r_[0,y]
            else:
                y=array(s["y"])
                x=np.arange(len(y)) if kind in ("bar","delta") else array(s["x"])
                check(len(x)==len(y),"x/y length mismatch")
            if kind in ("bar","delta"):
                labels=p["labels"]
                check(len(labels)==len(y),"Category count mismatch")
                if kind=="bar":
                    width=.8/len(series)
                    err=array(s["err"]) if "err" in s else None
                    check(err is None or (len(err)==len(y) and min(err)>=0 and s.get("interval")),"Specify err and interval definition")
                    bar_kw=dict(edgecolor="black",linewidth=.45) if variant=="paper" else {}
                    ax.bar(x+(k-(len(series)-1)/2)*width,y,width*.94,yerr=err,capsize=2,**style,**bar_kw)
                    ax.set_xticks(x,labels,rotation=p.get("rotation",0))
                else:
                    ax.barh(x,y,color=np.where(y>=0,color,"#758593"),label=name)
                    ax.set_yticks(x,labels)
                    ax.invert_yaxis()
                    ax.axvline(0,color=".25",lw=.7)
            elif kind=="scatter":
                ax.scatter(x,y,s=18,marker=paper.MARK[slot] if variant=="paper" else d["markers"][slot%len(d["markers"])] if d.get("markers") else ("D" if hi else MARKERS[i]),**style)
            else:
                if kind in ("roc","pr"):
                    check(min(x)>=0 and max(x)<=1 and min(y)>=0 and max(y)<=1,"ROC/PR expects fractions")
                check(np.all(np.diff(x)>=0) or (kind=="pr" and np.all(np.diff(x)<=0)),"Check x ordering")
                if kind=="roc":
                    check(np.all(np.diff(y)>=0),"ROC must be monotonic")
                if "lo" in s or "hi" in s:
                    lo,up=array(s["lo"]),array(s["hi"])
                    check(len(lo)==len(y)==len(up) and (lo<=up).all() and s.get("interval"),"Specify bounds and interval definition")
                    ax.fill_between(x,lo,up,color=color,alpha=.15,lw=0)
                marker=("D" if hi else MARKERS[i]) if kind=="line" and len(x)<=14 else None
                if variant=="paper":
                    line=paper.series(slot,color=color,markers=kind=="line" and len(x)<=14)
                    line.update(style)
                    ax.plot(x,y,drawstyle="steps-post" if kind=="ecdf" else "default",**line)
                    handles.setdefault(name,ax.lines[-1])
                    continue
                if d:
                    marker=d["markers"][slot%len(d["markers"])] if d["markers"] and kind=="line" else None
                ax.plot(x,y,linewidth=d.get("line_width",1.6 if hi else 1.2),ls="-" if hi or d else LINES[i],
                        marker=marker,markevery=max(1,len(x)//12),ms=d.get("marker_size",3.4),drawstyle="steps-post" if kind=="ecdf" else "default",**style)
            artists,labels=ax.get_legend_handles_labels()
            for label,artist in zip(labels,artists):
                handles.setdefault(label,artist)
        if kind=="ecdf":
            left=min(min(s["values"]) for s in series)
            right=max(max(s["values"]) for s in series)
            if "xlim" in p:
                left=min(left,p["xlim"][0])
                right=max(right,p["xlim"][1])
            for line in ax.lines:
                xs,ys=line.get_data()
                line.set_data(np.r_[left,xs,right],np.r_[0,ys,1])
            ax.relim()
            ax.autoscale_view()
        if kind in ("roc","pr"):
            ax.set(xlim=(0,1),ylim=(0,1))
        if kind=="ecdf":
            ax.set_ylim(0,1.02)
        curves = list(ax.lines)
        if "ref" in p:
            ax.axvline(p["ref"],lw=.8,color=".3",ls=":",zorder=0)
        ax.set(xlabel=p["xlabel"],ylabel=p["ylabel"])
        for axis in ("x","y"):
            if axis+"lim" in p:
                if (kind,axis) in (("bar","x"),("delta","y")):
                    limits=category_limits(ax,axis,p[axis+"lim"])
                else:
                    limits=bounds(p[axis+"lim"])
                if (kind,axis) in (("bar","y"),("delta","x")):
                    check(limits[0]<=0<=limits[1],"Bars must include zero")
                    ends=np.concatenate([array(s["y"])+sign*np.asarray(s.get("err",0)) for s in series for sign in (-1,1)])
                    check(limits[0]<=min(ends) and max(ends)<=limits[1],f"{axis}lim cuts off a bar or its error")
                getattr(ax,"set_"+axis+"lim")(limits)
            if p.get(axis+"log"):
                check(kind not in ("bar","delta") and getattr(ax.dataLim,axis+"min")>0,"Log requires positive data")
                getattr(ax,"set_"+axis+"scale")("log")
        if "xlim" in p or "ylim" in p:
            check_visible_series(ax, kind, curves)
        title=p.get("title","")
        if d.get("legend")=="inside" and c.get("legend",len(series)>1):
            ax.legend(loc=p.get("legend_loc","best"),frameon=d.get("legend_frame",False),framealpha=.93,
                      edgecolor="#CBCBCB",borderpad=.4,handlelength=1.7,labelspacing=.28)
        if variant=="paper" and len(panels)>1 and d["letters"]:
            paper.panel(ax,chr(97+j),title)
            continue
        if len(panels)>1 and d.get("letters",True):
            title=f"({chr(97+j)}) "+title
        if title:
            ax.set_title(title,fontsize=8.5,pad=4)
    for ax in list(axes.flat)[len(panels):]:
        ax.remove()
    top=1
    if d.get("legend","shared")=="shared" and c.get("legend",len(handles)>1):
        keys=[n for n in order if n in handles]
        for n in range(len(keys),0,-1):
            legend=fig.legend([handles[k] for k in keys],keys,loc="upper center",
                              ncol=n,frameon=False,columnspacing=1,handletextpad=.45)
            fig.canvas.draw()
            box=legend.get_window_extent().transformed(fig.transFigure.inverted())
            if box.width<.99:
                top=box.y0
                break
            legend.remove()
        else:
            raise ValueError("Shorten legend labels")
    fig.tight_layout(rect=(0,0,1,top),pad=.55,w_pad=.9,h_pad=.9)
    return fig

def grid(c,w,base):
    d=c["design"]
    headers=d.get("headers",True)
    rows,cols=c["rows"],c["columns"]
    check(rows and cols and len(set(cols))==len(cols),"Need rows and unique columns")
    norm=Normalize(*bounds(c["range"])) if "range" in c else None
    content=[]
    ratios=[]
    for r in rows:
        check(len(r["cells"])==len(cols),"Missing or extra cell")
        cells=[]
        for cell in r["cells"]:
            value=cell if isinstance(cell,dict) else {"image":cell}
            def read(path):
                path=base/path
                if path.suffix==".npy":
                    a=np.load(path,allow_pickle=False)
                else:
                    with Image.open(path) as im:
                        a=np.array(im.convert("RGB") if im.mode=="P" else im)
                check(a.ndim in (2,3) and np.isfinite(a).all(),"Invalid image")
                return a
            img=read(value["image"]) if "image" in value else None
            if "mask" in value:
                check(c["style"] in ("mask","paper") and img is not None and "map" not in value,"Use mask style with image + mask")
                mask=read(value["mask"])
                check(mask.ndim==2 and img.shape[:2]==mask.shape and img.ndim==3 and img.shape[2]==3 and img.dtype==np.uint8,"Require aligned RGB8 and scalar mask")
                if "threshold" in value:
                    mask=mask>=float(value["threshold"])
                else:
                    check(set(np.unique(mask))<={0,1} or set(np.unique(mask))<={0,255},"Continuous map needs explicit threshold")
                    mask=mask!=0
                a=d["opacity"]
                check(0<a<=1,"Invalid mask opacity")
                img=img.copy()
                img[mask]=np.rint((1-a)*img[mask]+a*255*np.array(mpl.colors.to_rgb(d["mask_color"]))).astype("uint8")
            score=read(value["map"]) if "map" in value else None
            if score is not None:
                check(norm is not None and score.ndim==2,"Scalar map requires shared range")
                if score.min()<norm.vmin or score.max()>norm.vmax:
                    print("Warning: values outside color scale in",value["map"],file=sys.stderr)
                check(img is None or img.shape[:2]==score.shape,"Overlay size mismatch")
            else:
                check(img is not None,"Empty cell")
            shape=(img if img is not None else score).shape[:2]
            check(not cells or shape==prev,"Register images in each row before rendering")
            prev=shape
            cells.append((img,score))
        h,b=shape
        roi=r.get("roi")
        if roi:
            x,y,dx,dy=roi
            check(all(type(v)==int for v in roi) and 0<=x<x+dx<=b and 0<=y<y+dy<=h,"Invalid ROI")
        if "gray_range" in c:
            low,high=bounds(c["gray_range"])
            if any(a is not None and a.ndim==2 and (a.min()<low or a.max()>high) for a,_ in cells):
                print("Warning: grayscale values outside gray_range in row",r.get("id",len(ratios)+1),file=sys.stderr)
        content.append((cells,roi,False))
        ratios.append(h/b)
        if roi:
            content.append((cells,roi,True))
            ratios.append(dy/dx)
    has_map=any(m is not None for cells,_,_ in content for _,m in cells)
    check(d.get("gap_pt",0)>=0,"Gaps cannot be negative")
    gap=d.get("gap_pt",2.88)/72
    head=(d.get("font_size",8)+d.get("header_pad",3)+6)/72 if headers else .015
    left=.06+(.24 if any(r.get("label") for r in rows) else 0)
    cellw=(w-left-.06-(len(cols)-1)*gap)/len(cols)
    check(cellw>0,"Increase width or reduce gutters")
    heights=np.array(ratios)*cellw
    bottom=.52 if has_map else .06
    H=sum(heights)+gap*(len(heights)-1)+bottom+head
    fig=plt.figure(figsize=(w,H))
    y0=H-head
    row_idx=-1
    for i,((cells,roi,zoom),height) in enumerate(zip(content,heights)):
        y0-=height
        if not zoom:
            row_idx+=1
            if rows[row_idx].get("label"):
                label=fig.text(.14/w,(y0+height/2)/H,rows[row_idx]["label"],rotation=90,va="center",ha="center")
                check(label.get_window_extent(fig.canvas.get_renderer()).height<height*fig.dpi,"Shorten row labels")
        for j,(a,m) in enumerate(cells):
            ax=fig.add_axes([(left+j*(cellw+gap))/w,y0/H,cellw/w,height/H])
            ax.axis("off")
            if i==0 and headers:
                title=ax.set_title(cols[j],pad=d.get("header_pad",3),fontsize=d.get("font_size",8))
                check(title.get_window_extent(fig.canvas.get_renderer()).width<cellw*fig.dpi,"Shorten column headers")
            if roi:
                x,y,dx,dy=roi
            def crop(v):
                return v[y:y+dy,x:x+dx] if zoom else v
            # Nearest shows real pixels when enlarging but drops thin lines and defects when shrinking.
            shrinks=(dx if zoom else b)>cellw*c.get("dpi",300)
            interpolation="antialiased" if shrinks else "nearest"
            if a is not None:
                if a.ndim==2:
                    check("gray_range" in c,"Set gray_range for grayscale images or masks")
                    ax.imshow(crop(a),cmap="gray",norm=Normalize(*bounds(c["gray_range"])),interpolation=interpolation)
                else:
                    check(a.dtype==np.uint8 or (a.min()>=0 and a.max()<=1),"Use uint8 RGB or floats in [0,1]")
                    ax.imshow(crop(a),interpolation=interpolation)
            if m is not None:
                ax.imshow(crop(m),norm=norm,cmap=c.get("cmap","viridis"),interpolation=interpolation,
                          alpha=c.get("alpha",.65) if a is not None else 1.)
            if roi and not zoom:
                for color,lw in [("black",1.35),(d.get("roi_color","#FFDD55"),.75)]:
                    ax.add_patch(Rectangle((x-.5,y-.5),dx,dy,fill=False,ec=color,lw=lw))
        y0-=gap
    if has_map:
        ca=fig.add_axes([.25,.35/H,.50,.075/H])
        fig.colorbar(mpl.cm.ScalarMappable(norm=norm,cmap=c.get("cmap","viridis")),cax=ca,
                     orientation="horizontal",label=c["scale_label"]).ax.xaxis.labelpad=1
    return fig

def render(spec,out):
    c=json.loads(spec.read_text(encoding="utf8"))
    if "theme" in c:
        theme=json.loads((spec.parent/c["theme"]).read_text(encoding="utf8"))
        allowed={"style","font","colors","order","highlight","design","legend","venue","width","height","size","cols","dpi","cmap","alpha"}
        check(set(theme)<=allowed,"Theme may contain only design settings")
        c={**theme,**c,"design":{**theme.get("design",{}),**c.get("design",{})}}
    w=c["width"] if "width" in c else venue_width(c.get("venue","two-column"),"full" if c.get("size","double")=="double" else "column")
    check(("panels" in c)!=("rows" in c),"Choose panels or rows")
    c=resolve(c)
    c.pop("theme",None)
    d=c["design"]
    fs=d.get("font_size",8)
    mpl.rcdefaults()
    mpl.rcParams.update({"font.family":c.get("font",d.get("font","DejaVu Sans")),"font.size":fs,"axes.labelsize":fs,
        "xtick.labelsize":fs-.5,"ytick.labelsize":fs-.5,"legend.fontsize":fs-.5,"axes.spines.top":False,
        "axes.spines.right":False,"axes.linewidth":.65,"xtick.major.size":2.5,"ytick.major.size":2.5,
        "pdf.fonttype":42,"savefig.facecolor":"white"})
    if c["style"]=="paper":
        c["resolved_font"]=paper.configure(font=c.get("font",paper.FAMILY))
    fig=quantitative(c,w) if "panels" in c else grid(c,w,spec.parent)
    fig.canvas.draw()
    renderer=fig.canvas.get_renderer()
    for a in fig.axes:
        if c["style"]=="signed":
            boxes=[t.get_window_extent(renderer) for t in a.texts]
            check(not any(b.overlaps(o) for i,b in enumerate(boxes) for o in boxes[i+1:]),"Increase height for direct labels")
        for labels in (a.get_xticklabels(),a.get_yticklabels()):
            boxes=[l.get_window_extent(renderer) for l in labels if l.get_visible() and l.get_text()]
            check(not any(b.overlaps(d) for b,d in zip(boxes,boxes[1:])),"Tick overlap: change labels or width")
        if not fig.bbox.padded(1).contains(*a.get_tightbbox(renderer).get_points()[0]) or not fig.bbox.padded(1).contains(*a.get_tightbbox(renderer).get_points()[1]):
            raise ValueError("Content outside canvas: adjust width, labels or height")
    out.parent.mkdir(parents=True,exist_ok=True)
    paper.save(fig,out,dpi=c.get("dpi",300))
    plt.close(fig)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec",type=Path)
    parser.add_argument("out",type=Path,help="Output stem")
    args=parser.parse_args()
    render(args.spec,args.out)
