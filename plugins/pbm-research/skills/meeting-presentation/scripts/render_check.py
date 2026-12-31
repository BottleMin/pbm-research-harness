"""Compare the white meeting template with rendered PNGs. No font install or OCR."""
from io import BytesIO
from pathlib import Path
import re

from PIL import Image, ImageChops, ImageStat
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN


def pages(folder, count):
    """Accept one numbered PNG per slide, including zero-padded exports."""
    files = {}
    for path in Path(folder).glob("*.png"):
        m = re.search(r"(\d+)$", path.stem)
        if not m:
            continue
        number = int(m[1])
        if number in files:
            raise ValueError(f"렌더링 이미지 번호 중복: {number}")
        files[number] = path
    if set(files) != set(range(1, count + 1)):
        raise ValueError(f"렌더링 이미지 필요: {folder}에 1~{count}번 PNG를 한 장씩 두세요")
    return files


def _text(frame, crop, scale, label, review, check_alignment=False):
    """Ink is only a screening signal. A PDF can contain invisible, extractable text."""
    runs = [r for p in frame.paragraphs for r in p.runs if r.text.strip()]
    if not runs:
        return
    # Black/dark text on white or light gray. Ignore faint borders and antialiasing.
    ink = crop.convert("L").point(lambda x: 255 if x < 155 else 0)
    bounds = ink.getbbox()
    ko_area = sum(len(re.findall("[가-힣]", r.text)) * ((r.font.size.pt if r.font.size else 16) * scale)**2
                  for r in runs)
    if ko_area and (not bounds or ink.histogram()[255] < .05 * ko_area):
        review(f"{label} 한글 누락 의심")
    if not bounds and check_alignment and not ko_area:
        review(f"{label} 글 상자에 글자가 보이지 않음")
    if not bounds or not check_alignment:
        return
    # Compare the visible glyphs to the padded box, not to the slide origin.
    x0, y0, x1, y1 = bounds
    ml, mt, mr, mb = (m.pt * scale for m in (frame.margin_left, frame.margin_top,
                                             frame.margin_right, frame.margin_bottom))
    em = max(r.font.size.pt if r.font.size else 16 for r in runs) * scale
    tol = max(3, .55 * em)
    paras = frame.paragraphs
    # PowerPoint adds extra leading above the first line for proportional spacing.
    spacing = paras[0].line_spacing
    if isinstance(spacing, float):
        mt += (spacing - 1) * em * 1.2125
    if abs(y0 - mt) > tol or y1 > crop.height - mb + tol or crop.height - mb - y1 > em:
        review(f"{label} 글과 상자의 세로 정렬 확인")
    if any(p._p.pPr is not None and p._p.pPr.get("marL") for p in paras):
        return
    align = {p.alignment for p in paras}
    if len(align) == 1:
        left, right = x0 - ml, crop.width - mr - x1
        shift = {PP_ALIGN.LEFT: left, PP_ALIGN.CENTER: (left - right) / 2,
                 PP_ALIGN.RIGHT: right}.get(align.pop() or PP_ALIGN.LEFT, 0)
        if abs(shift) > tol:
            review(f"{label} 글과 상자의 가로 정렬 확인")


def _poster(shape, crop, label, fail, review):
    try:
        with Image.open(BytesIO(shape.poster_frame.blob)) as image:
            expected = image.convert("RGB").resize((128, 72))
    except (AttributeError, KeyError, OSError, ValueError):
        fail(f"{label} 영상 표지 없음 또는 읽기 실패")
        return
    actual = crop.resize(expected.size)
    if max(ImageStat.Stat(actual).stddev) < 2:
        fail(f"{label} 렌더링한 영상 표지가 비어 있음")
    elif max(ImageStat.Stat(ImageChops.difference(expected, actual)).rms) > 24:
        review(f"{label} 렌더링과 원본 영상 표지가 다름")


def check_page(path, shapes, width, height, fail, review):
    with Image.open(path) as src:
        page = src.convert("RGB")
    sx, sy = page.width / width, page.height / height
    if abs(sx / sy - 1) > .01:
        fail("렌더링과 슬라이드 비율이 다름")
        return

    def region(x, y, w, h):
        return page.crop((round(x * sx), round(y * sy), round((x + w) * sx), round((y + h) * sy)))

    for sh, (x, y, w, h) in shapes:
        if (min(w * sx, h * sy) < 2 or sh.rotation or min(x, y) < -.01
                or x + w > width + .01 or y + h > height + .01):
            continue
        label = f"개체 {sh.shape_id}"
        if sh.shape_type == MSO_SHAPE_TYPE.MEDIA:
            _poster(sh, region(x, y, w, h), label, fail, review)
        elif sh.has_text_frame and sh.text.strip():
            tx = sh._element.nvSpPr.cNvSpPr.get("txBox") == "1"
            _text(sh.text_frame, region(x, y, w, h), sx / 72, label, review, tx)
        elif sh.has_table:
            table = sh.table
            for i, row in enumerate(table.rows):
                cx = x
                rh = h * row.height / sh.height
                for j, cell in enumerate(row.cells):
                    cw = w * table.columns[j].width / sh.width
                    if not cell.is_spanned and cell.span_width == cell.span_height == 1 and min(cw * sx, rh * sy) > 8:
                        tile = region(cx, y, cw, rh)
                        tile = tile.crop((2, 2, tile.width - 2, tile.height - 2))
                        _text(cell.text_frame, tile, sx / 72, f"{label} 표 {i+1}행 {j+1}열", review)
                    cx += cw
                y += rh
