"""미팅 자료 규칙 점검.  python check_deck.py deck.pptx
[수정]은 규칙 위반, [확인]은 눈으로 판단할 항목이다. 위반이 있으면 종료 코드 1."""
import argparse
import re
from types import SimpleNamespace
from pptx import Presentation
from pptx.enum.shapes import PP_PLACEHOLDER
from pptx.oxml.ns import qn
if __package__:
    from . import example_style, render_check, textbox
    from .deck_kit import Deck
else:
    import example_style
    from deck_kit import Deck
    import render_check
    import textbox

OK_FONT = {"Tahoma", "맑은 고딕", "Malgun Gothic", "Cambria Math", "Arial", "Symbol", "Wingdings"}
OK_SIZE = {14, 16, 17, 18, 24}
NUM = re.compile(r"^[\s\d.,%+\-−–/()×±~]+$")
CONCL = re.compile(r"(함|음|됨|임|짐|옴|남|봄|바꿈|있다|없다|했다|된다|인가\??|는가\??|\d+개)$")


def leaves(shapes, dx=0, dy=0, sx=1, sy=1):
    for sh in shapes:
        if sh.shape_type == 6:
            x = sh._element.grpSpPr.find(qn("a:xfrm"))
            if x is None or x.find(qn("a:chOff")) is None:
                continue
            co, ce = x.find(qn("a:chOff")), x.find(qn("a:chExt"))
            kx = sh.width / max(int(ce.get("cx")), 1) * sx
            ky = sh.height / max(int(ce.get("cy")), 1) * sy
            yield from leaves(sh.shapes, dx + sh.left * sx - int(co.get("x")) * kx,
                              dy + sh.top * sy - int(co.get("y")) * ky, kx, ky)
        elif sh.left is not None and sh.width is not None:
            yield sh, [(dx + sh.left * sx) / 914400, (dy + sh.top * sy) / 914400,
                       sh.width * sx / 914400, sh.height * sy / 914400]


def est_height(sh, w):
    if textbox.is_vertical(sh):
        return 0  # 세로쓰기는 저장된 상자 높이를 쓴다
    l, tp, rr, b = textbox.insets(textbox.body_pr(sh))
    return (textbox.text_height(sh, w * 914400 - l - rr) + tp + b) / 914400


def table_height(table):
    """글에 밀려 늘어난 행까지 더한 표 높이(인치). 편집기는 파일에 적힌 행 높이보다 글을 우선한다."""
    total = 0
    for row in table.rows:
        need = row.height
        for j, cell in enumerate(row.cells):
            if cell.is_spanned or cell.span_height > 1 or not cell.text_frame.text.strip():
                continue
            width = sum(table.columns[k].width for k in range(j, j + cell.span_width))
            text = SimpleNamespace(_element=cell._tc, text_frame=cell.text_frame)
            need = max(need, textbox.text_height(text, width - cell.margin_left - cell.margin_right)
                       + cell.margin_top + cell.margin_bottom)
        total += need
    return total / 914400


def outside(sh, g, width, height, tolerance):
    x, y, w, h = g
    if round(getattr(sh, "rotation", 0) / 90) % 2:  # 옆으로 누운 개체는 보이는 폭과 높이가 바뀐다
        x, y, w, h = x + (w - h) / 2, y + (h - w) / 2, h, w
    return min(x, y) < -tolerance or x + w > width + tolerance or y + h > height + tolerance


def has_notes(slide):
    # AlternateContent can hide the notes body from python-pptx's shapes collection.
    if not slide.has_notes_slide:
        return False
    for shape in slide.notes_slide._element.iter(qn("p:sp")):
        ph = shape.find(".//" + qn("p:ph"))
        if ph is None or ph.get("type") == "body":
            if any((run.text or "").strip() for run in shape.iter(qn("a:t"))):
                return True
    return False


def check(path, renders=None, *, example=None):
    ref = example_style.local_path(example)
    styles = Deck(example=ref).styles if ref else {}
    title_size = styles.get("title", {}).get("size") or 24
    body_size = styles.get("body", {}).get("size") or 16
    fonts_used = {node.get("typeface") for style in styles.values()
                  for tag, node in style.get("attrs", {}).items() if tag in ("a:latin", "a:ea")}
    body_fill = styles.get("body", {}).get("attrs", {}).get("a:solidFill", ())
    body_colors = {"000000"} | {c.get("val") for c in body_fill if c.tag == qn("a:srgbClr")}
    prs = Presentation(path)
    fix, look = [], []
    width, height = prs.slide_width / 914400, prs.slide_height / 914400
    pages = {}
    if renders is not None:
        try:
            pages = render_check.pages(renders, len(prs.slides))
        except (OSError, ValueError) as error:
            fix.append(f"덱: {error}")
    for i, s in enumerate(prs.slides, 1):
        t = s.shapes.title.text.strip() if s.shapes.title is not None else ""
        F = lambda m: fix.append(f"{i}장: {m}")
        K = lambda m: look.append(f"{i}장: {m}")
        if i in pages:
            try:
                render_check.check_page(pages[i], leaves(s.shapes), width, height, F, K)
            except (OSError, ValueError) as error:
                F(f"렌더링 검사 실패: {error}")
        xml = s._element.xml
        cover = s.slide_layout._element.get("type") == "title" or s.slide_layout.name == "제목 슬라이드"
        if has_notes(s):
            F("발표자 노트 있음")
        if not cover:
            if not t:
                K("레이아웃 제목 없음")
            else:
                sz = {r.font.size.pt for p in s.shapes.title.text_frame.paragraphs for r in p.runs if r.font.size}
                if sz and sz != {title_size}:
                    K(f"제목 크기 {sorted(sz)} ({title_size:g}pt)")
                if CONCL.search(t):
                    K(f"제목이 결론 문장으로 보임: '{t}' → 주제명으로")
        fonts = set(re.findall(r'<a:(?:latin|ea|cs) typeface="([^"+][^"]*)"', xml)) - OK_FONT - fonts_used
        if fonts:
            K(f"다른 글꼴 {sorted(fonts)} → 예시의 같은 요소와 대조하고 예시가 없으면 기본 서체 확인")
        sizes, body, boxes, ntext = set(), [], [], 0
        for gsh in textbox.walk(s.shapes):
            if gsh.shape_type == 6 and textbox.group_scaled(gsh):
                F("그룹 배율이 남아 글과 상자가 어긋남 → textbox.py repair")
        for sh, g in leaves(s.shapes):
            title = s.shapes.title is not None and sh.shape_id == s.shapes.title.shape_id
            text = sh.text_frame.text.strip()[:14] if getattr(sh, "has_text_frame", False) else ""
            if not cover and outside(sh, g, width, height, 0.01 if text else 0.05):
                F(f"글 '{text}' 상자가 화면 밖" if text else f"개체 {sh.shape_id} '{sh.name}' 화면 밖")
            if getattr(sh, "has_table", False) and sh.has_table:
                rows = [[c for c in r.cells] for r in sh.table.rows]
                for cell in (c for row in rows for c in row):
                    fill = cell._tc.find(qn("a:tcPr") + "/" + qn("a:solidFill"))
                    if fill is not None and len(fill) and fill[0].get("val") not in ("FFFFFF", "bg1", "lt1"):
                        K("표 배경색 있음")
                        break
                if any(r.font.bold for c in rows[0] for p in c.text_frame.paragraphs for r in p.runs):
                    F("표 머리글이 굵음")
                for j in range(len(rows[0])):
                    col = [r[j] for r in rows[1:] if r[j].text.strip()]
                    if col and all(NUM.match(c.text) for c in col):
                        if any(p.alignment is None or int(p.alignment) != 2 for c in col for p in c.text_frame.paragraphs):
                            F(f"표 숫자 열 '{rows[0][j].text}' 가운데 정렬 아님")
                small = {r.font.size.pt for row in rows for c in row for p in c.text_frame.paragraphs
                         for r in p.runs if r.font.size and r.font.size.pt < 11}
                if small:
                    K(f"표 글자 크기 {sorted(small)} 작음")
                g = g[:3] + [max(g[3], table_height(sh.table))]
                boxes.append(("표", g, True))
            elif sh.has_text_frame and sh.text_frame.text.strip():
                if ((sh.is_placeholder and sh.placeholder_format.type == PP_PLACEHOLDER.FOOTER)
                        or re.search(r"^\s*(?:각주|바닥글|footnotes?)\s*[:：]", sh.text, re.I | re.M)):
                    F("각주·바닥글 삭제 → 필요한 정보는 본문·표·그림에 통합")
                if not cover and re.search(r"[?？]\s*$", sh.text_frame.text, re.M):
                    K("의문형 문장 확인 → 결과·한계·후속 제안으로 정리")
                if not title:
                    ntext += 1
                    body.append(sh.text_frame.text)
                    for p in sh.text_frame.paragraphs:
                        for r in p.runs:
                            if r.font.size:
                                sizes.add(r.font.size.pt)
                    if textbox.is_plain_text(sh):
                        label = f"개체 {sh.shape_id}"
                        issues = textbox.format_problems(sh)
                        if issues:
                            K(f"{label} 편집 서식 확인 ({', '.join(issues)})")
                        for warning in textbox.size_warnings(sh):
                            K(f"{label} {warning}")
                    if not cover:
                        g = g[:3] + [max(g[3] if textbox.is_vertical(sh) or "spAutoFit" not in sh._element.xml else 0, est_height(sh, g[2]))]
                    x = sh._element.xml
                    cols = set(re.findall(r'<a:rPr[^>]*>\s*<a:solidFill>\s*<a:srgbClr val="(\w+)"', x)) - body_colors
                    if cols:
                        F(f"색 글자 {sorted(cols)}")
                    if textbox.has_gray_fill(sh):
                        K("회색 상자 확인 → 배경 채움 제거")
                elif not cover:
                    g = g[:3] + [max(g[3], est_height(sh, g[2]))]
                boxes.append((("제목" if title else "글 '" + sh.text_frame.text.strip()[:14] + "'"), g, True))
            elif sh.shape_type == 13 or "graphicFrame" in sh._element.tag or sh.shape_type == 16:
                boxes.append(("그림", g, False))
        if cover:
            continue
        bad = sizes - OK_SIZE - {body_size}
        if bad:
            F(f"글자 크기 {sorted(bad)} (본문 기준 {body_size:g}pt, 각주 없이 작성)")
        joined = "\n".join(body)
        if re.search(r"^\s*[•·\-]\s", joined, re.M):
            F("글머리 기호를 글자로 입력함 → 목록 서식")
        if re.search(r"(합니다|입니다|습니다)[.\s]*$", joined, re.M):
            F("본문에 '~합니다'체 → 명사·음슴체")
        if len(re.findall(r"(?:함|음|됨|임)\.", joined)) >= 2:
            K("본문이 마침표 문장으로 이어짐 → • 항목과 ⇒ 결론으로")
        if ntext >= 6:
            K(f"글 상자 {ntext}개. 같은 주제의 본문이 불필요하게 나뉘었는지 확인")
        for a in range(len(boxes)):
            na, (x, y, w, h), ta = boxes[a]
            if ta and y + h > height + 0.01:
                K(f"{na} 넘침 추정 (아래 끝 {y + h:.2f}인치)")
            for b in range(a + 1, len(boxes)):
                nb, (X, Y, W, H), tb = boxes[b]
                if not (ta or tb):
                    continue
                ox, oy = min(x + w, X + W) - max(x, X), min(y + h, Y + H) - max(y, Y)
                if ox > 0.15 and oy > 0.12:
                    K(f"{na} ↔ {nb} 겹침 추정 ({oy:.2f}인치)")
    return fix, look


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path")
    parser.add_argument("--renders", help="전 장의 번호순 PNG가 있는 폴더 (slide-1.png 등)")
    parser.add_argument("--example", help="서식 예시 경로 (기본은 작업 폴더의 example.pptx)")
    args = parser.parse_args()
    fix, look = check(args.path, args.renders, example=args.example)
    for tag, ms in (("[수정]", fix), ("[확인]", look)):
        group = {}
        for m in ms:
            where, what = m.split(": ", 1)
            group.setdefault(" ".join(what.split()), []).append(where.rstrip("장"))
        for what, where in group.items():
            print(tag, ", ".join(dict.fromkeys(where)) + ("" if where[0] == "덱" else "장") + ":", what)
    print(f"-- 수정 {len(fix)}건, 확인 {len(look)}건")
    raise SystemExit(int(bool(fix)))
