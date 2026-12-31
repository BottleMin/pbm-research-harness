"""글 상자와 글이 어긋나지 않게 하는 도구.

문제: 글을 도형(고정 높이, 세로 가운데 맞춤)으로 넣으면 상자와 글의 크기가 따로 놀아,
      PowerPoint에서 고칠 때 상자를 지우고 다시 만들어야 한다.
기준: 진짜 텍스트 상자(txBox=1) + 자동 높이(spAutoFit) + 위쪽 맞춤 + 기본 여백 + 글에 딱 맞는 높이.

  python textbox.py check  deck.pptx              어긋난 상자 찾기
  python textbox.py repair deck.pptx out.pptx     제자리에서 진짜 텍스트 상자로 바꾸기 (글 위치 유지)
  python textbox.py repair deck.pptx out.pptx --merge   같은 영역의 소제목·본문 상자를 하나로 합치기까지

세로쓰기 글은 높이로 맞춤을 판단할 수 없어 진단과 수리에서 제외하고 그대로 둔다.
"""
import argparse
import copy
import math
import re
import unicodedata
from pathlib import Path

from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from lxml import etree
from pptx import Presentation
from pptx.oxml.ns import qn

PT = 12700
IN_X, IN_Y = 91440, 45720       # 텍스트 상자 기본 여백
LINE = 1.2125                   # PowerPoint가 저장한 상자 높이에서 역산한 줄 높이 / 글자 크기
GAP_SZ = 9                      # 묶음 사이 빈 문단

# Tahoma 글자 폭(1/1000 em), 문자 32~126. 글꼴이 없는 환경에서도 줄바꿈을 추정한다.
_REG = [313,332,401,728,546,977,674,211,383,383,546,728,303,363,303,382] + [546]*10 + [354,354,728,728,728,474,909,600,589,601,678,561,521,667,675,373,417,588,498,771,667,708,551,708,621,557,584,656,597,902,581,576,559,383,382,383,728,546,546,525,553,461,553,526,318,553,558,229,282,498,229,840,558,543,553,553,360,446,334,558,498,742,495,498,444,480,382,480,728]
_BOLD = [293,343,489,818,637,1199,781,275,454,454,637,818,313,431,313,577] + [637]*10 + [363,363,818,818,818,566,920,685,686,667,757,615,581,745,764,483,500,696,572,893,771,770,657,770,726,633,612,739,675,1028,685,670,623,454,577,454,818,637,546,599,632,527,629,594,382,629,640,302,363,603,302,954,640,617,629,629,434,515,416,640,579,890,604,576,526,623,637,623,818]


def char_em(c, bold=False):
    o = ord(c)
    if 32 <= o < 127:
        return (_BOLD if bold else _REG)[o - 32] / 1000
    if 0xAC00 <= o <= 0xD7A3:
        return 0.92                                  # 맑은 고딕 한글
    if unicodedata.east_asian_width(c) in "WF" or c in "→⇒←↔①②③④⑤⑥⑦⑧⑨":
        return 1.0
    if c in "·’‘":
        return 0.35
    return 0.62


def wrap_count(chars, width_pt):
    """chars: [(글자, 폭pt)]. 단어 단위로 줄바꿈한 줄 수."""
    s = "".join(c for c, _ in chars)
    w = [x for _, x in chars]
    lines, x = 1, 0.0
    for m in re.finditer(r"[\n\v]|[^\s]+|[^\S\n\v]+", s):
        g, gw = m[0], sum(w[m.start():m.end()])
        if g in "\n\v":
            lines, x = lines + 1, 0.0
        elif not g.strip():
            x += gw
        else:
            if x and x + gw > width_pt + 0.01:
                lines, x = lines + 1, 0.0
            while gw > width_pt > 0:                 # 상자보다 긴 단어
                lines, gw = lines + 1, gw - width_pt
            x += gw
    return lines


def plain_lines(text, size, width_pt, bold=False):
    return wrap_count([(c, char_em(c, bold) * size) for c in text], width_pt)


# ---------------------------------------------------------------- 상자 읽기
def body_pr(sh):
    return sh._element.txBody.find(qn("a:bodyPr"))


def fit_mode(b):
    for c in b:
        t = c.tag.split("}")[1]
        if t in ("spAutoFit", "normAutofit", "noAutofit"):
            return t
    return None


def insets(b):
    return [int(b.get(k, d)) for k, d in (("lIns", IN_X), ("tIns", IN_Y), ("rIns", IN_X), ("bIns", IN_Y))]


def is_vertical(sh):
    return body_pr(sh).get("vert", "horz") != "horz"


def _lst_default(sh, lvl):
    ls = sh._element.txBody.find(qn("a:lstStyle"))
    for tag in (f"a:lvl{lvl + 1}pPr", "a:defPPr"):
        e = ls.find(qn(tag)) if ls is not None else None
        d = e.find(qn("a:defRPr")) if e is not None else None
        if d is not None:
            return d
    return None


def run_size(sh, p, rp):
    """실제로 보이는 크기(pt)와 굵기. 글 상자의 lstStyle까지 본다."""
    pp = p._p.pPr
    defaults = pp.find(qn("a:defRPr")) if pp is not None else None
    styles = (rp, defaults, _lst_default(sh, p.level))
    sz = next((e.get("sz") for e in styles if e is not None and "sz" in e.attrib), 1800)
    b = next((e.get("b") for e in styles if e is not None and "b" in e.attrib), "0")
    return int(sz) / 100, b in ("1", "true")


def _measure(sh, inner_w=None):
    """글만의 (줄바꿈 없는 가장 긴 줄의 폭, 높이). 단위 EMU, inner_w는 안쪽 폭."""
    b = body_pr(sh)
    l, t, r, _ = insets(b)
    W = (inner_w if inner_w is not None else sh.width - l - r) / PT
    if b.get("wrap") == "none":
        W = 1e9
    h = widest = 0.0
    for i, p in enumerate(sh.text_frame.paragraphs):
        pPr = p._p.pPr
        ind = int(pPr.get("marL", 0)) / PT if pPr is not None else 0
        chars, mx = [], 0
        for e in p._p:
            t = e.tag.split("}")[1]
            if t == "r":
                rp = e.find(qn("a:rPr"))
                sz, bold = run_size(sh, p, rp)
                k = 0.66 if rp is not None and int(rp.get("baseline", 0) or 0) else 1
                mx = max(mx, sz)
                chars += [(c, char_em(c, bold) * sz * k) for c in (e.find(qn("a:t")).text or "")]
            elif t == "br":
                chars.append(("\n", 0))
            elif t == "endParaRPr" and not chars:
                mx = run_size(sh, p, e)[0]
        if not mx:
            mx = run_size(sh, p, None)[0]
        if pPr is not None:
            for tag, first in (("a:spcBef", False), ("a:spcAft", True)):
                q = pPr.find(qn(tag))
                pts = q.find(qn("a:spcPts")) if q is not None else None
                if pts is not None and (first or i):
                    h += int(pts.get("val")) / 100
        spacing = p.line_spacing
        line_pt = spacing.pt if hasattr(spacing, "pt") else mx * LINE * (spacing or 1.0)
        h += wrap_count(chars, W - ind) * line_pt
        x = 0.0
        for c, cw in chars:
            x = 0.0 if c in "\n\v" else x + cw
            widest = max(widest, ind + x)
    return int(widest * PT), int(h * PT)


def text_height(sh, inner_w=None):
    """글만의 높이(EMU). inner_w: 안쪽 폭(EMU)."""
    return _measure(sh, inner_w)[1]


def _place(sh, left, top, width, height):
    """회전하지 않은 좌표로 상자를 옮긴다. 회전축이 상자 중심이라, 중심이 움직인 만큼도 함께 돌려 글이 보이던 자리를 지킨다."""
    dx = left + width / 2 - (sh.left + sh.width / 2)
    dy = top + height / 2 - (sh.top + sh.height / 2)
    a = math.radians(sh.rotation)
    left += dx * math.cos(a) - dy * math.sin(a) - dx
    top += dx * math.sin(a) + dy * math.cos(a) - dy
    sh.left, sh.top, sh.width, sh.height = int(left), int(top), int(width), int(height)


def _nowrap_box(sh, natural_w):
    """줄바꿈 없는 글이 보이던 (왼쪽 끝, 폭). 글은 맞춤 방향에 따라 상자 밖으로 넘친다."""
    l, _, r, _ = insets(body_pr(sh))
    pPr = sh.text_frame.paragraphs[0]._p.pPr
    align = pPr.get("algn", "l") if pPr is not None else "l"
    spare = sh.width - l - r - natural_w
    return sh.left + l + {"ctr": spare / 2, "r": spare}.get(align, 0), natural_w


def refit(sh, max_width=None):
    """글을 바꾼 뒤 반드시 부른다. 위치와 폭은 그대로 두고 높이만 글에 맞춘다. 세로쓰기는 그대로 둔다.

    줄바꿈이 꺼진 상자는 폭도 글을 따라간다. max_width(EMU)를 넘으면 그 폭에서 줄바꿈한다.
    """
    if is_vertical(sh):
        return sh
    b = body_pr(sh)
    l, t, r, bo = insets(b)
    left, width = sh.left, sh.width
    if b.get("wrap") == "none":
        text_left, natural_w = _nowrap_box(sh, _measure(sh)[0])
        left, width = text_left - l, natural_w + l + r
        if max_width is not None and width > max(max_width, sh.width):
            left, width = sh.left, max(max_width, sh.width)
            b.set("wrap", "square")
    _place(sh, left, sh.top, width, text_height(sh, width - l - r) + t + bo)
    return sh


# ---------------------------------------------------------------- 진단

def has_gray_fill(sh):
    """기존 미팅 자료의 연회색 텍스트 상자만 구분한다."""
    if sh._element.nvSpPr.cNvSpPr.get("txBox") != "1":
        return False
    rgb = sh._element.spPr.find(qn("a:solidFill") + "/" + qn("a:srgbClr"))
    return rgb is not None and rgb.get("val", "").upper() == "F2F2F2"


def is_plain_text(sh):
    """채우기와 테두리가 없어 글 상자 노릇만 하는 개체인가."""
    if not getattr(sh, "has_text_frame", False) or sh.is_placeholder or not sh.text_frame.text.strip():
        return False
    if is_vertical(sh):
        return False
    el = sh._element
    sp = el.spPr
    if el.find(qn("p:style")) is not None and (sp.find(qn("a:noFill")) is None or sp.find(qn("a:ln") + "/" + qn("a:noFill")) is None):
        return False  # 도형 스타일의 채우기나 테두리가 보인다
    if any(sp.find(qn(f"a:{k}")) is not None for k in ("solidFill", "gradFill", "blipFill", "pattFill")):
        return False
    ln = sp.find(qn("a:ln"))
    if ln is not None and ln.find(qn("a:noFill")) is None and len(ln):
        return False
    g = sp.find(qn("a:prstGeom"))
    return g is None or g.get("prst") == "rect"


def format_problems(sh):
    """이 글 상자를 PowerPoint에서 고칠 때 생길 문제 목록."""
    out, b = [], body_pr(sh)
    if sh._element.nvSpPr.cNvSpPr.get("txBox") != "1":
        out.append("도형으로 만든 글")
    if fit_mode(b) != "spAutoFit":
        out.append("높이 고정" if fit_mode(b) != "normAutofit" else "글자 자동 축소")
    if b.get("anchor") in ("ctr", "b"):
        out.append("세로 가운데·아래 맞춤")
    ls = sh._element.txBody.find(qn("a:lstStyle"))
    if ls is not None and len(ls):
        out.append("상자 안에 숨은 기본 서식")
    return out


def height_warning(sh):
    """수동 편집으로 높이만 달라진 경우도 검사한다. 3pt 이하는 추정 오차로 본다."""
    _, top, _, bottom = insets(body_pr(sh))
    delta = (sh.height - text_height(sh) - top - bottom) / PT
    if abs(delta) > 3:
        return f"상자가 추정 글 높이보다 {abs(delta):.0f}pt {'큼' if delta > 0 else '작음'}"
    return None


def width_warning(sh):
    """줄바꿈이 꺼진 글이 상자 밖으로 나간 경우. 글자 폭 추정 오차를 고려해 넉넉히 본다."""
    b = body_pr(sh)
    if b.get("wrap") != "none":
        return None
    l, _, r, _ = insets(b)
    inner = sh.width - l - r
    over = _measure(sh)[0] - inner
    return f"글이 상자 폭보다 {over / PT:.0f}pt 긺" if over > max(12 * PT, 0.15 * inner) else None


def size_warnings(sh):
    return [w for w in (height_warning(sh), width_warning(sh)) if w]


def problems(sh):
    return format_problems(sh) + size_warnings(sh)


def group_scaled(g):
    """글이 든 그룹이 늘어나 있으면 (가로, 세로) 배율. 그림만 든 그룹은 문제가 없어 넘긴다."""
    if not any(getattr(s, "has_text_frame", False) and s.text_frame.text.strip() for s in walk(g.shapes)):
        return None
    x = g._element.grpSpPr.find(qn("a:xfrm"))
    ce = x.find(qn("a:chExt")) if x is not None else None
    if x is None or x.get("rot") or x.get("flipH") or x.get("flipV"):
        return None
    if ce is None or not int(ce.get("cx")) or not int(ce.get("cy")):
        return None
    kx, ky = g.width / int(ce.get("cx")), g.height / int(ce.get("cy"))
    return (kx, ky) if abs(kx - 1) > 0.01 or abs(ky - 1) > 0.01 else None


def walk(shapes):
    for sh in shapes:
        yield sh
        if sh.shape_type == 6:
            yield from walk(sh.shapes)


# ---------------------------------------------------------------- 수리
_KEEP_FONT = {"Cambria Math", "Symbol", "Wingdings"}


def _clean_runs(sh):
    """숨은 기본 서식을 글자로 옮기고, 글꼴과 검정색 지정은 지워 테마를 따르게 한다."""
    for p in sh.text_frame.paragraphs:
        for e in list(p._p):
            t = e.tag.split("}")[1]
            if t == "pPr":
                continue
            rp = e if t == "endParaRPr" else e.find(qn("a:rPr"))
            sz, bold = run_size(sh, p, rp)
            if rp is None:
                if t not in ("r", "br"):
                    continue
                rp = etree.Element(qn("a:rPr")); e.insert(0, rp)
            rp.set("sz", str(int(sz * 100)))
            if bold:
                rp.set("b", "1")
            elif "b" in rp.attrib:
                del rp.attrib["b"]
            for c in list(rp):
                k = c.tag.split("}")[1]
                if k in ("latin", "ea", "cs") and c.get("typeface") not in _KEEP_FONT:
                    rp.remove(c)
                elif k == "solidFill" and len(c) and c[0].get("val") in ("000000", "tx1"):
                    rp.remove(c)
        # 읽기 전에 지우면 단락 기본 크기가 18pt로 바뀌어 높이가 달라진다.
        if p._p.pPr is not None:
            for d in p._p.pPr.findall(qn("a:defRPr")):
                p._p.pPr.remove(d)
    ls = sh._element.txBody.find(qn("a:lstStyle"))
    if ls is not None:
        for c in list(ls):
            ls.remove(c)


def _drop_style(sh):
    """도형 스타일을 지운다. 스타일이 정하던 글자색은 글자에 옮겨 보이던 색을 지킨다."""
    style = sh._element.find(qn("p:style"))
    if style is None:
        return
    color = style.find(qn("a:fontRef"))
    if color is not None and len(color) and color[0].get("val") not in ("tx1", "dk1"):
        for p in sh.text_frame.paragraphs:
            for r in p.runs:
                rp = r._r.get_or_add_rPr()
                if rp.find(qn("a:solidFill")) is None:
                    fill = etree.Element(qn("a:solidFill"))
                    fill.append(copy.deepcopy(color[0]))
                    rp.insert(int(rp.find(qn("a:ln")) is not None), fill)
    sh._element.remove(style)


def normalize(sh):
    """글이 보이던 자리를 지키면서 진짜 텍스트 상자로 바꾼다. 개체 자체는 그대로라 애니메이션도 남는다."""
    b = body_pr(sh)
    l, t, r, bo = insets(b)
    inner_w, inner_h = sh.width - l - r, sh.height - t - bo
    natural_w, th = _measure(sh, inner_w)
    left = sh.left + l
    nowrap = b.get("wrap") == "none"
    if nowrap:
        # 줄바꿈 없는 글은 한 줄로 보이던 모습을 지키고 상자 폭을 글에 맞춘다.
        left, inner_w = _nowrap_box(sh, natural_w)
    top = sh.top + t + {"ctr": (inner_h - th) / 2, "b": inner_h - th}.get(b.get("anchor"), 0)
    _drop_style(sh)
    _clean_runs(sh)
    for k in list(b.attrib):
        del b.attrib[k]
    for c in list(b):
        b.remove(c)
    b.set("wrap", "none" if nowrap else "square")
    etree.SubElement(b, qn("a:spAutoFit"))
    _place(sh, left - IN_X, top - IN_Y, inner_w + 2 * IN_X, th + 2 * IN_Y)
    nv = sh._element.nvSpPr.cNvSpPr
    nv.set("txBox", "1")
    for c in list(nv):
        nv.remove(c)
    ln = sh._element.spPr.find(qn("a:ln"))
    if ln is not None:
        sh._element.spPr.remove(ln)
    return sh


def fix_title(sh):
    """제목이 레이아웃의 자리와 서식을 다시 따르게 한다."""
    b = body_pr(sh)
    if fit_mode(b) != "noAutofit" and b.get("anchor") is None and "lIns" not in b.attrib:
        return False
    _clean_runs(sh)
    for k in list(b.attrib):
        del b.attrib[k]
    for c in list(b):
        b.remove(c)
    etree.SubElement(b, qn("a:normAutofit"))
    for c in list(sh._element.spPr):
        sh._element.spPr.remove(c)
    return True


def unscale_group(g):
    """늘어난 그룹은 상자만 커지고 글자는 그대로라 어긋난다. 배율을 풀어 실제 크기로 적는다."""
    k = group_scaled(g)
    if not k:
        return False
    x = g._element.grpSpPr.find(qn("a:xfrm"))
    co, ce = x.find(qn("a:chOff")), x.find(qn("a:chExt"))
    ox, oy = int(co.get("x")), int(co.get("y"))
    for s in g.shapes:
        s.left, s.top = int(g.left + (s.left - ox) * k[0]), int(g.top + (s.top - oy) * k[1])
        s.width, s.height = int(s.width * k[0]), int(s.height * k[1])
    co.set("x", str(g.left)); co.set("y", str(g.top))
    ce.set("cx", str(g.width)); ce.set("cy", str(g.height))
    return True


def _is_head(p):
    rs = [r for r in p.runs if r.text.strip()]
    return bool(rs) and all(r.font.bold for r in rs)


def merge_columns(slide, max_gap=1.6):
    """같은 자리에 위아래로 쌓인 글 상자를 하나로 합친다. 사이에 그림이나 표가 있으면 합치지 않는다."""
    animated = set(re.findall(r'spid="(\d+)"', etree.tostring(slide._element).decode()))
    boxes = sorted((s for s in slide.shapes if is_plain_text(s) and str(s.shape_id) not in animated), key=lambda s: s.top)
    others = [s for s in slide.shapes if s not in boxes and s.width and s.top is not None]
    used, n = set(), 0
    for a in boxes:
        if a.shape_id in used:
            continue
        stack, bottom = [a], a.top + a.height
        for c in boxes:
            if c.shape_id in used or c is a or c.top < bottom - 30000:
                continue
            if abs(c.left - a.left) > 140000 or abs(c.width - a.width) > 320000 or c.top - bottom > max_gap * 914400:
                continue
            if any(o.left < a.left + a.width and o.left + o.width > a.left and o.top < c.top and o.top + o.height > bottom
                   for o in others + [q for q in boxes if q not in stack and q is not c and q.shape_id not in used]):
                break
            stack.append(c); bottom = c.top + c.height
        if len(stack) < 2:
            continue
        top0, mid = a.top, (a.top + bottom) / 2
        beside = any(o.top < bottom and o.top + o.height > a.top and
                     (o.left + o.width <= a.left + 150000 or o.left >= a.left + a.width - 150000) for o in others)
        body = a._element.txBody
        if any(body_pr(c).get("wrap") != "none" for c in stack):
            body_pr(a).set("wrap", "square")
        for c in stack[1:]:
            ps = c.text_frame.paragraphs
            if _is_head(ps[0]) or not _is_head(a.text_frame.paragraphs[-1]):
                g = etree.SubElement(body, qn("a:p"))
                etree.SubElement(g, qn("a:endParaRPr")).set("sz", str(GAP_SZ * 100))
            for p in ps:
                body.append(copy.deepcopy(p._p))
            c._element.getparent().remove(c._element)
            used.add(c.shape_id); n += 1
        refit(a)
        a.top = int(mid - a.height / 2) if beside else top0   # 그림 옆이면 가운데 높이, 아니면 시작 자리 유지
    return n


def save_copy(prs, dst):
    """Write a new output without speaker notes. Never overwrite a source or another result."""
    with Path(dst).open("xb") as output:
        for slide in prs.slides:
            for rel in list(slide.part.rels.values()):
                if rel.reltype == RT.NOTES_SLIDE:
                    slide.part.drop_rel(rel.rId)
        prs.save(output)


def repair(src, dst, merge=False):
    prs = Presentation(src)
    c = dict(글상자=0, 제목=0, 그룹=0, 합침=0)
    for s in prs.slides:
        for sh in list(walk(s.shapes)):
            if sh.shape_type == 6:
                c["그룹"] += unscale_group(sh)
            elif is_plain_text(sh):
                if format_problems(sh):
                    normalize(sh)
                elif size_warnings(sh):
                    refit(sh)
                else:
                    continue
                c["글상자"] += 1
        t = s.shapes.title
        if t is not None and s.slide_layout.name == "제목만":
            c["제목"] += fix_title(t)
        if merge:
            c["합침"] += merge_columns(s)
    save_copy(prs, dst)
    return c


def check(path):
    out = []
    for i, s in enumerate(Presentation(path).slides, 1):
        for sh in walk(s.shapes):
            if sh.shape_type == 6:
                if group_scaled(sh):
                    out.append((i, sh.name, ["그룹 배율이 풀리지 않음"]))
            elif is_plain_text(sh):
                p = problems(sh)
                if p:
                    out.append((i, sh.text_frame.text.strip()[:16].replace("\n", " "), p))
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check").add_argument("source")
    edit = commands.add_parser("repair")
    edit.add_argument("source")
    edit.add_argument("destination")
    edit.add_argument("--merge", action="store_true")
    args = parser.parse_args()
    if args.command == "check":
        findings = check(args.source)
        for i, name, issues in findings:
            print(f"{i}장 '{name}': {', '.join(issues)}")
        print(f"-- 확인할 글 상자 또는 그룹 {len(findings)}개")
        raise SystemExit(int(bool(findings)))
    counts = repair(args.source, args.destination, args.merge)
    print(", ".join(f"{k} {v}" for k, v in counts.items()))
