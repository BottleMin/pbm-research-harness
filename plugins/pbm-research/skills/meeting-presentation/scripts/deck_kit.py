"""미팅 자료 제작 도구. 개인정보를 제거한 기본 마스터로 편집 가능한 슬라이드를 만든다.

글 표기 (줄 단위)
  "# 소제목"   굵은 소제목
  "- 항목"     • 항목
  "> 부연"     바로 위 항목 안에서 줄을 바꿔 "→ 부연"
  "=> 결론"    ⇒ 결론
  ""           소제목 사이 간격
  그 밖        글머리 기호 없는 일반 줄
줄 안에서 **굵게**, EAD_{ACT}(아래첨자), G^{1}(위첨자)를 쓸 수 있다.
"""
import os
import re
import sys
import uuid
from itertools import groupby
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
if __package__:
    from . import textbox
else:
    import textbox
TEMPLATE = os.path.join(HERE, "..", "assets", "template.pptx")
TABLE_GRID = "{5940675A-B579-460E-94D1-54222C63F5DA}"  # PowerPoint '스타일 없음, 표 눈금'
L, R, TOP, BOTTOM = 0.30, 13.03, 0.80, 7.20            # 본문 영역(인치)
FULL = R - L
LINE = textbox.LINE
INSET_X, INSET_Y = 0.1, 0.05
SECTION_URI = "{521415D9-36F7-43E2-AB2F-B90AF26B5E84}"

_TOK = re.compile(r"(\*\*.+?\*\*|_\{.+?\}|\^\{.+?\})")


def plain(s):
    return re.sub(r"\*\*|_\{|\^\{|\}", "", s)


def n_lines(s, size, w, bold=False):
    """폭 w(인치)에 넣었을 때 줄 수. 테마 글꼴의 폭으로 추정한다."""
    return textbox.plain_lines(s, size, w * 72, bold)


def parse(lines):
    if isinstance(lines, str):
        lines = lines.strip("\n").split("\n")
    out = []
    for ln in lines:
        s = ln.strip()
        if s.startswith("# "):
            out.append(["head", s[2:]])
        elif s.startswith("=> "):
            out.append(["concl", s[3:]])
        elif s.startswith("- "):
            out.append(["item", s[2:]])
        elif s.startswith("> ") and out:
            out[-1][1] += "\v→ " + s[2:]
        elif not s:
            out.append(["gap", ""])
        else:
            out.append(["plain", s])
    return out


def _runs(p, s, size, bold=False):
    for i, seg in enumerate(s.split("\v")):
        if i:
            p.add_line_break()
        for tok in filter(None, _TOK.split(seg)):
            b, base = bold, None
            if tok.startswith("**"):
                tok, b = tok[2:-2], True
            elif tok.startswith("_{"):
                tok, base = tok[2:-1], "-25000"
            elif tok.startswith("^{"):
                tok, base = tok[2:-1], "30000"
            r = p.add_run()
            r.text = tok
            if size:
                r.font.size = Pt(size)
            if b:
                r.font.bold = True
            if base:
                r._r.get_or_add_rPr().set("baseline", base)


def _bullet(p, kind):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", "285750"); pPr.set("indent", "-285750")
    face, ch = ("Arial", "•") if kind == "item" else ("Arial", "⇒")
    f = etree.SubElement(pPr, qn("a:buFont")); f.set("typeface", face)
    etree.SubElement(pPr, qn("a:buChar")).set("char", ch)


def _fill(tf, lines, size, align=None):
    first = True
    for kind, s in parse(lines):
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        if align:
            p.alignment = align
        if kind == "gap":
            etree.SubElement(p._p, qn("a:endParaRPr")).set("sz", "900")
            continue
        if kind in ("item", "concl"):
            _bullet(p, kind)
        _runs(p, s, size, bold=(kind == "head"))


class Deck:
    def __init__(self, template=TEMPLATE):
        self.prs = Presentation(template)
        self.layouts = {l.name: l for l in self.prs.slide_layouts}
        self.editing = False
        self.parts = []  # 장마다의 기·승·전·결·부록

    def _warn(self, slide, bottom, what):
        if bottom > BOTTOM + 0.01:
            n = len(self.prs.slides)
            print(f"[주의] {n}장 {what}: 아래 끝 {bottom:.2f}인치 > {BOTTOM}. 글을 줄이거나 장을 나눌 것", file=sys.stderr)

    # ---- 장 만들기
    @classmethod
    def open(cls, path):
        """기존 덱을 고칠 때. 장은 d.prs.slides[i]로 꺼낸다. 원본과 다른 이름으로 저장한다."""
        d = cls(path); d.editing = True
        return d

    def cover(self, title, date):
        self.parts.append("표지")
        s = self.prs.slides.add_slide(self.layouts["제목 슬라이드"])
        s.shapes.title.text = title
        s.placeholders[1].text = date
        for ph in list(s.placeholders):
            if ph.placeholder_format.idx not in (0, 1):
                ph._element.getparent().remove(ph._element)
        return s

    def slide(self, title, part=None):
        """part는 선택 사항이다. 지정한 순서대로 구역을 만든다."""
        self.parts.append(part)
        s = self.prs.slides.add_slide(self.layouts["제목만"])
        _runs(s.shapes.title.text_frame.paragraphs[0], title, 24)  # 굵기는 레이아웃에서 상속
        return s

    def _sections(self):
        P14 = "http://schemas.microsoft.com/office/powerpoint/2010/main"
        root = self.prs.part._element
        ext_lst = root.find(qn("p:extLst"))
        if ext_lst is None:
            ext_lst = etree.SubElement(root, qn("p:extLst"))
        for e in list(ext_lst):
            if e.get("uri") == SECTION_URI:
                ext_lst.remove(e)
        ext = etree.Element(qn("p:ext")); ext.set("uri", SECTION_URI)
        ext_lst.insert(0, ext)
        lst = etree.SubElement(ext, f"{{{P14}}}sectionLst", nsmap={"p14": P14})
        ids = [x.get("id") for x in self.prs.slides._sldIdLst]
        for part, group in groupby(zip(ids, self.parts), key=lambda item: item[1]):
            sec = etree.SubElement(lst, f"{{{P14}}}section")
            sec.set("name", part or "본문")
            sec.set("id", "{" + str(uuid.uuid4()).upper() + "}")
            sl = etree.SubElement(sec, f"{{{P14}}}sldIdLst")
            for slide_id, _ in group:
                etree.SubElement(sl, f"{{{P14}}}sldId").set("id", slide_id)

    # ---- 요소
    def text(self, s, lines, x=L, y=TOP, w=FULL, size=16, center=None, fill=None, pad=(INSET_X, INSET_Y)):
        """글 상자 하나. center=(위, 높이)를 주면 그 구간의 가운데 높이에 맞춘다. 아래 끝 y를 돌려준다."""
        tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(0.5))
        tf = tb.text_frame
        tf.word_wrap = True
        body = tf._txBody.find(qn("a:bodyPr"))
        for c in list(body):
            body.remove(c)
        etree.SubElement(body, qn("a:spAutoFit"))
        if pad != (INSET_X, INSET_Y):
            for k, v in zip(("lIns", "tIns", "rIns", "bIns"), (pad[0], pad[1]) * 2):
                body.set(k, str(Inches(v)))
        if fill:
            tb.fill.solid(); tb.fill.fore_color.rgb = RGBColor.from_string(fill)
        _fill(tf, lines, size)
        textbox.refit(tb)  # 높이를 글에 맞춘다. 편집기와 글꼴에 따라 차이가 날 수 있다
        h = tb.height / 914400
        if center:
            y = max(center[0] + (center[1] - h) / 2, 0.68)
            tb.top = Inches(y)
        self._warn(s, y + h, "글 상자")
        return y + h

    def replace_text(self, tb, lines, size=16):
        """이미 있는 텍스트 상자의 글을 바꾼다. 상자를 지우고 다시 만들지 않는다. 아래 끝 y를 돌려준다."""
        if textbox.is_plain_text(tb) and textbox.format_problems(tb):
            textbox.normalize(tb)
        body = tb.text_frame._txBody
        for p in body.findall(qn("a:p"))[1:]:
            body.remove(p)
        first = body.find(qn("a:p"))
        for c in list(first):
            first.remove(c)
        _fill(tb.text_frame, lines, size)
        textbox.refit(tb)
        return (tb.top + tb.height) / 914400

    def picture(self, s, img, x, y, w=None, h=None, alt=""):
        """비율을 지키며 (w, h) 안에 최대로 넣는다. (x, y, 폭, 높이)를 돌려준다."""
        from PIL import Image
        with Image.open(img) as im:
            r = im.width / im.height
        if w and h:
            fw, fh = (w, w / r) if w / r <= h else (h * r, h)
        else:
            fw, fh = (w, w / r) if w else (h * r, h)
        pic = s.shapes.add_picture(img, Inches(x), Inches(y), Inches(fw), Inches(fh))
        pic._element.nvPicPr.cNvPr.set("descr", alt)
        return x, y, fw, fh

    def wide_figure(self, s, img, left, right=None, max_h=4.4, size=16, alt=""):
        """가로로 넓은 그림: 그림은 위, 글은 아래 2단(right가 없으면 1단)."""
        from PIL import Image
        with Image.open(img) as im:
            r = im.width / im.height
        w = min(FULL, max_h * r)
        _, y, _, h = self.picture(s, img, (13.333 - w) / 2, TOP, w=w, alt=alt)
        ty = y + h + 0.2
        if right:
            a = self.text(s, left, 0.22, ty, 6.33, size)
            b = self.text(s, right, 6.67, ty, 6.42, size)
            return max(a, b)
        return self.text(s, left, L, ty, FULL, size)

    def side_figure(self, s, img, lines, fig_w=6.8, max_h=6.2, size=16, alt=""):
        """그 밖의 그림: 그림은 왼쪽, 글은 오른쪽 가운데 높이."""
        x, y, w, h = self.picture(s, img, L, TOP + 0.05, w=fig_w, h=max_h, alt=alt)
        tx = x + w + 0.27
        self.text(s, lines, tx, w=R - tx, size=size, center=(y, h))
        return x, y, w, h

    def table(self, s, rows, x=L, y=1.0, w=FULL, col_w=None, size=16, center_cols=None, row_h=None):
        """얇은 검은 격자 표. center_cols를 안 주면 숫자 열만 가운데로 맞춘다. 아래 끝 y를 돌려준다."""
        nr, nc = len(rows), len(rows[0])
        col_w = [c * w / sum(col_w) for c in col_w] if col_w else [w / nc] * nc
        if center_cols is None:
            num = re.compile(r"^[\s\d.,%+\-−–—/()×→~±*]+[a-zA-Z초장개]*\**$")
            center_cols = [j for j in range(nc) if all(num.match(plain(str(r[j]))) for r in rows[1:])]
        hs = []
        for r in rows:
            k = max(n_lines(plain(str(c)), size, cw - 0.2, "**" in str(c)) for c, cw in zip(r, col_w))
            hs.append(max(row_h or 0.42, k * size * LINE / 72 + 0.14))
        gf = s.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(sum(hs)))
        tblPr = gf._element.graphic.graphicData.tbl.tblPr
        for a in list(tblPr.attrib):
            del tblPr.attrib[a]
        tblPr.find(qn("a:tableStyleId")).text = TABLE_GRID
        for j, cw in enumerate(col_w):
            gf.table.columns[j].width = Inches(cw)
        for i, r in enumerate(rows):
            gf.table.rows[i].height = Inches(hs[i])
            for j, c in enumerate(r):
                cell = gf.table.cell(i, j)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                p = cell.text_frame.paragraphs[0]
                if j in center_cols:
                    p.alignment = PP_ALIGN.CENTER
                _runs(p, str(c), size)
        self._warn(s, y + sum(hs), "표")
        return y + sum(hs)

    def mark(self, s, x, y, w, h):
        """그림에서 짚을 곳에 빨간 테두리."""
        b = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        b.fill.background(); b.line.color.rgb = RGBColor(0xFF, 0, 0); b.line.width = Pt(2.25)
        b.shadow.inherit = False
        return b

    def questions(self, s, qs, y, size=18):
        """논의 질문 연회색 상자. 번호(①②…)는 자동으로 붙는다."""
        lines = []
        for i, q in enumerate(qs):
            lines += ([""] if i else []) + [f"# {chr(0x2460 + i)} {q}"]
        end = self.text(s, lines, L, y, FULL, size, fill="F2F2F2", pad=(0.157, 0.118))
        return end

    def video(self, s, mp4, poster, ratio=16 / 9):
        """화면을 거의 채우는 영상. poster(첫 화면 그림)를 꼭 준다."""
        h = min(7.40 - 0.70, 12.1 / ratio); w = h * ratio
        return s.shapes.add_movie(mp4, Inches((13.333 - w) / 2), Inches(0.70), Inches(w), Inches(h),
                                  poster_frame_image=poster, mime_type="video/mp4")

    def save(self, path):
        if not self.editing and any(part and part != "표지" for part in self.parts):
            self._sections()
        textbox.save_copy(self.prs, path)
        return path
