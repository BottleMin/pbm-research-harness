"""Summarize vector artwork inside a PDF figure crop. Requires PyMuPDF."""
from collections import Counter
from pathlib import Path
import argparse,json
import fitz

def color(v):
    if v is None:
        return None
    return "#"+"".join(f"{int(round(255*t)):02X}" for t in v)

def inspect(path,page,rect):
    with fitz.open(path) as doc:
        p=doc[page-1]
        if p.rotation:
            raise ValueError("Use an upright, unrotated PDF")
        box=p.rect if rect is None else fitz.Rect(*rect)
        if page<1 or box.is_empty or not p.rect.contains(box):
            raise ValueError("Invalid page or crop")
        fonts=Counter()
        for b in p.get_text("dict",clip=box,flags=0)["blocks"]:
            for line in b.get("lines",[]):
                for s in line["spans"]:
                    fonts[s["font"],round(s["size"],2)]+=len(s["text"].strip())
        strokes=Counter()
        fills=Counter()
        for item in p.get_drawings():
            r=item["rect"]
            if not box.contains(r.tl) or not box.contains(r.br):
                continue
            if item.get("color") is not None:
                strokes[color(item["color"]),round(item.get("width") or 0,3),item.get("dashes")]+=1
            if item.get("fill") is not None:
                fills[color(item["fill"])]+=1
        images=[fitz.Rect(im["bbox"]) & box for im in p.get_image_info() if box.intersects(im["bbox"])]
        return dict(page=page,box_pt=list(box),aspect=round(box.width/box.height,4),
          fonts_by_characters=[dict(font=k[0],pt=k[1],characters=n) for k,n in fonts.most_common(12)],
          strokes_by_path=[dict(rgb=k[0],pt=k[1],dash=k[2],paths=n) for k,n in strokes.most_common(24)],
          fills_by_path=fills.most_common(16),image_boxes_pt=[list(r) for r in images],
          note="Page-space points. Confirm role assignments visually. Raster content has no internal vector measurements.")
if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf",type=Path)
    parser.add_argument("--page",type=int,default=1)
    parser.add_argument("--box",nargs=4,type=float,metavar=("LEFT","TOP","RIGHT","BOTTOM"))
    a=parser.parse_args()
    print(json.dumps(inspect(a.pdf,a.page,a.box),indent=2))
