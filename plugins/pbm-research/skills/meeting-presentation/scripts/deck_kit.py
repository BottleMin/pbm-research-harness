"""미팅 자료 제작 도구. 개인정보를 제거한 기본 마스터로 편집 가능한 슬라이드를 만든다.

글 표기 (줄 단위)
  "# 소제목"   굵은 소제목
  "- 항목"     • 항목
  "> 부연"     바로 위 항목 안에서 줄을 바꿔 "→ 부연"
  "=> 결론"    ⇒ 결론
  ""           명시적으로 넣은 빈 문단
  그 밖        글머리 기호 없는 일반 줄
**굵게**, $x_{i} + y^{2}$ 같은 간단한 수식(Cambria Math)을 지원한다.
특별히 강조할 결과나 판단만 ==문장 전체==로 표시한다.
"""
import os
import re
import sys
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
if __package__:
    from . import example_style, textbox
else:
    import example_style
    import textbox
TEMPLATE = os.path.join(HERE, "..", "assets", "template.pptx")
TABLE_GRID = "{5940675A-B579-460E-94D1-54222C63F5DA}"  # PowerPoint '스타일 없음, 표 눈금'
L, R, TOP, BOTTOM = 0.30, 13.03, 0.80, 7.20            # 본문 영역(인치)
FULL = R - L
LINE = textbox.LINE
INSET_X, INSET_Y = 0.1, 0.05

_HIGHLIGHT = re.compile(r"(?<!=)==(?![=\s])(.+?)(?<![=\s])==(?!=)")
_BOLD = re.compile(r"(\*\*.+?\*\*)")
_BASE = re.compile(r"(_\{.+?\}|\^\{.+?\})")
_MATH = re.compile(r"(\$(?!\s)[^$]+(?<!\s)\$|[A-Za-z0-9α-ωΑ-Ω]*(?:[_^]\{[^{}]+\})+)")


def plain(s):
    s = _HIGHLIGHT.sub(r"\1", s)
    s = _MATH.sub(lambda m: m[0].strip("$"), s)
    return re.sub(r"\*\*|_\{|\^\{|\}", "", s)


def n_lines(s, size, w, bold=False):
    """폭 w(인치)에 넣었을 때 줄 수. 테마 글꼴의 폭으로 추정한다."""
    return textbox.plain_lines(s, size, w * 72, bold)


def parse(lines):
    if not isinstance(lines, str):
        lines = "\n".join(lines)
    out = []
    for ln in lines.strip("\n").split("\n"):
        s = ln.strip()
        if s.startswith("# "):
            out.append(["head", s[2:]])
        elif s.startswith("=> "):
            out.append(["concl", s[3:]])
        elif s.startswith("- "):
            out.append(["item", s[2:]])
        elif s.startswith("> "):
            above = next((line for line in reversed(out) if line[0] != "gap"), None)
            if above:  # 사이에 빈 줄이 있어도 위 항목에 붙인다
                above[1] += "\v→ " + s[2:]
            else:
                out.append(["plain", "→ " + s[2:]])
        elif not s:
            out.append(["gap", ""])
        else:
            out.append(["plain", s])
    return out


def _runs(p, s, size, bold=False):
    for i, seg in enumerate(re.split(r"[\n\v]", s)):
        if i:
            p.add_line_break()
        for j, span in enumerate(_HIGHLIGHT.split(seg)):
            _span(p, span, size, bold, j % 2 == 1)


def _span(p, span, size, bold, highlight):
    for part in filter(None, _BOLD.split(span)):
        strong = bool(_BOLD.fullmatch(part))
        for j, chunk in enumerate(_MATH.split(part[2:-2] if strong else part)):
            formula = j % 2
            for tok in filter(None, _BASE.split(chunk.strip("$") if formula else chunk)):
                r = p.add_run()
                if _BASE.fullmatch(tok):
                    r._r.get_or_add_rPr().set("baseline", "-25000" if tok[0] == "_" else "30000")
                    tok = tok[2:-1]
                r.text = tok
                if highlight:
                    mark = etree.SubElement(r._r.get_or_add_rPr(), qn("a:highlight"))
                    etree.SubElement(mark, qn("a:srgbClr"), val="FFFF00")
                if formula:
                    r.font.name = "Cambria Math"
                if size:
                    r.font.size = Pt(size)
                if bold or strong:
                    r.font.bold = True


def _bullet(p, kind):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", "285750"); pPr.set("indent", "-285750")
    face, ch = ("Arial", "•") if kind == "item" else ("Arial", "⇒")
    f = etree.SubElement(pPr, qn("a:buFont")); f.set("typeface", face)
    etree.SubElement(pPr, qn("a:buChar")).set("char", ch)


def _fill(tf, lines, size, style):
    first = True
    for kind, s in parse(lines):
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        if kind == "gap":
            etree.SubElement(p._p, qn("a:endParaRPr")).set("sz", "900")
            continue
        p.line_spacing = 1.0
        p.space_before = Pt(0)
        p.space_after = Pt(4)
        if kind in ("item", "concl"):
            _bullet(p, kind)
        _runs(p, s, size, bold=(kind == "head"))
        example_style.apply(p, style)


class Deck:
    def __init__(self, template=None, *, example=None):
        self.prs = Presentation(template or TEMPLATE)
        self.layouts = {l.name: l for l in self.prs.slide_layouts}
        path = example_style.local_path(example) if template is None else None
        self.styles = example_style.load(path, self) if path else {}
        self.left, self.top, self.full, self.bottom = L, TOP, FULL, BOTTOM
        if self.styles:
            self.full, self.bottom = self.prs.slide_width.inches - 2 * L, self.prs.slide_height.inches - L
            if "title" in self.styles:
                layout = self.layouts["제목만"]
                title = layout.placeholders.get(0)
                self.left, self.full = title.left.inches, title.width.inches
                bottom = title.top + title.height
                header = max((sh.top + sh.height for sh in layout.shapes if sh.top <= bottom
                              and sh.height < self.prs.slide_height / 2), default=bottom)
                self.top = max(TOP, header / 914400 + .2)

    def _heading(self, shape, text, role):
        style = self.styles.get(role)
        if role != "title" and not style:
            shape.text = text
            return
        p = shape.text_frame.paragraphs[0]
        _runs(p, text, style.get("size") if style else 24)
        example_style.apply(p, style)

    def _warn(self, slide, bottom, what):
        if bottom > self.bottom + 0.01:
            n = len(self.prs.slides)
            print(f"[주의] {n}장 {what}: 아래 끝 {bottom:.2f}인치 > {self.bottom}. 글을 줄이거나 장을 나눌 것", file=sys.stderr)

    # ---- 장 만들기
    @classmethod
    def open(cls, path):
        """기존 덱을 고칠 때. 장은 d.prs.slides[i]로 꺼낸다. 원본과 다른 이름으로 저장한다."""
        return cls(path)

    def cover(self, title, date):
        s = self.prs.slides.add_slide(self.layouts["제목 슬라이드"])
        self._heading(s.shapes.title, title, "cover")
        self._heading(s.placeholders[1], date, "date")
        for ph in list(s.placeholders):
            if ph.placeholder_format.idx not in (0, 1):
                ph._element.getparent().remove(ph._element)
        return s

    def slide(self, title):
        s = self.prs.slides.add_slide(self.layouts["제목만"])
        self._heading(s.shapes.title, title, "title")
        return s

    # ---- 요소
    def text(self, s, lines, x=None, y=None, w=None, size=None, center=None, fill=None, pad=(INSET_X, INSET_Y)):
        """한 주제의 문단을 한 상자에 넣는다. center=(위, 높이)로 세로 중앙에 맞춘다. 아래 끝 y를 돌려준다."""
        x, y = self.left if x is None else x, self.top if y is None else y
        w = self.full if w is None else w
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
        style = self.styles.get("body", {})
        _fill(tf, lines, size or style.get("size") or 16, style)
        textbox.refit(tb)  # 높이를 글에 맞춘다. 편집기와 글꼴에 따라 차이가 날 수 있다
        h = tb.height / 914400
        if center:
            y = max(center[0] + (center[1] - h) / 2, 0.68)
            tb.top = Inches(y)
        self._warn(s, y + h, "글 상자")
        return y + h

    def replace_text(self, tb, lines, size=None):
        """이미 있는 텍스트 상자의 글을 바꾼다. 상자를 지우고 다시 만들지 않는다. 아래 끝 y를 돌려준다."""
        if textbox.is_plain_text(tb) and textbox.format_problems(tb):
            textbox.body_pr(tb).set("wrap", "square")  # 새 글은 원래 상자 폭 안에서 줄바꿈
            textbox.normalize(tb)
        layout = [(p.alignment, p.line_spacing, p.space_before, p.space_after)
                  for p in tb.text_frame.paragraphs]
        body = tb.text_frame._txBody
        for p in body.findall(qn("a:p"))[1:]:
            body.remove(p)
        first = body.find(qn("a:p"))
        for c in list(first):
            first.remove(c)
        style = self.styles.get("body", {})
        _fill(tb.text_frame, lines, size or style.get("size") or 16, style)
        if textbox.has_gray_fill(tb) and body.find(".//" + qn("a:highlight")) is not None:
            tb.fill.background()
        for i, p in enumerate(tb.text_frame.paragraphs):
            p.alignment, p.line_spacing, p.space_before, p.space_after = layout[min(i, len(layout) - 1)]
        textbox.refit(tb, self.prs.slide_width - Inches(L) - tb.left)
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

    def wide_figure(self, s, img, left, right=None, max_h=4.4, size=None, alt=""):
        """그림 아래에 한 단으로 쓴다. 두 대상을 직접 비교할 때만 right를 지정한다."""
        from PIL import Image
        with Image.open(img) as im:
            r = im.width / im.height
        if self.styles:
            max_h = min(max_h, self.bottom - self.top - .6)
        w = min(self.full, max_h * r)
        x = self.left + (self.full - w) / 2 if self.styles else (13.333 - w) / 2
        _, y, _, h = self.picture(s, img, x, self.top, w=w, alt=alt)
        ty = y + h + 0.2
        if right:
            half = self.full / 2
            lx, lw, rx, rw = (self.left, half, self.left + half, half) if self.styles else (.22, 6.33, 6.67, 6.42)
            a = self.text(s, left, lx, ty, lw, size)
            b = self.text(s, right, rx, ty, rw, size)
            return max(a, b)
        return self.text(s, left, self.left, ty, self.full, size)

    def side_figure(self, s, img, lines, fig_w=6.8, max_h=6.2, size=None, alt=""):
        """직접 대조할 때 그림은 왼쪽, 글은 오른쪽 가운데 높이에 둔다."""
        if self.styles:
            max_h = min(max_h, self.bottom - self.top - .05)
        x, y, w, h = self.picture(s, img, self.left, self.top + 0.05, w=fig_w, h=max_h, alt=alt)
        tx = x + w + 0.27
        self.text(s, lines, tx, w=self.left + self.full - tx, size=size, center=(y, h))
        return x, y, w, h

    def table(self, s, rows, x=None, y=None, w=None, col_w=None, size=None, center_cols=None, row_h=None):
        """얇은 검은 격자 표. center_cols를 안 주면 숫자 열만 가운데로 맞춘다. 아래 끝 y를 돌려준다."""
        style = self.styles.get("table", {})
        size = size or style.get("size") or 16
        x, y = self.left if x is None else x, max(1., self.top) if y is None else y
        w = self.full if w is None else w
        nr, nc = len(rows), len(rows[0])
        col_w = [c * w / sum(col_w) for c in col_w] if col_w else [w / nc] * nc
        if center_cols is None:
            num = re.compile(r"^[\s\d.,%+\-−–—/()×→~±*]+[a-zA-Z초장개]*\**$")
            filled = [[v for v in (plain(str(r[j])).strip() for r in rows[1:]) if v] for j in range(nc)]
            center_cols = [j for j in range(nc) if filled[j] and all(map(num.match, filled[j]))]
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
                example_style.apply(p, style)
        self._warn(s, y + sum(hs), "표")
        return y + sum(hs)

    def mark(self, s, x, y, w, h):
        """그림에서 짚을 곳에 빨간 테두리."""
        b = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        b.fill.background(); b.line.color.rgb = RGBColor(0xFF, 0, 0); b.line.width = Pt(2.25)
        b.shadow.inherit = False
        return b

    def video(self, s, mp4, poster, ratio=16 / 9):
        """화면을 거의 채우는 영상. poster(첫 화면 그림)를 꼭 준다."""
        top = self.top if self.styles else .70
        h = min(self.bottom + .2 - top, min(12.1, self.full) / ratio); w = h * ratio
        x = self.left + (self.full - w) / 2 if self.styles else (13.333 - w) / 2
        return s.shapes.add_movie(mp4, Inches(x), Inches(top), Inches(w), Inches(h),
                                  poster_frame_image=poster, mime_type="video/mp4")

    def save(self, path):
        textbox.save_copy(self.prs, path)
        return path
