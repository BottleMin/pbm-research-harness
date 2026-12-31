"""Read presentation styles into the clean master. Never import slides or notes."""
from collections import Counter
from copy import deepcopy
from io import BytesIO
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE, PP_PLACEHOLDER as PH
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn, nsmap


def local_path(example):
    if example is False:
        return None
    path = Path(example or "example.pptx")
    if example is not None and not path.is_file():
        raise FileNotFoundError(path)
    return path if path.is_file() else None


_has_rel = etree.XPath("boolean(.//@r:*)", namespaces=nsmap("r"))


def _copy_style(src, dst, tags):
    for tag in tags:
        node = src.find(qn(tag))
        if node is None or _has_rel(node):
            continue
        old = dst.find(qn(tag))
        if old is None:
            dst.append(deepcopy(node))
        else:
            dst.replace(old, deepcopy(node))


def _placeholder(src, dst):
    _copy_style(src._element, dst._element, ("p:spPr",))
    _copy_style(src.text_frame._txBody, dst.text_frame._txBody, ("a:bodyPr", "a:lstStyle"))


def _decorations(layer, layout, cover_size=None):
    """Only static master/layout art and the cover backdrop. Rebind local images."""
    bg = layer._element.cSld.find(qn("p:bg"))
    nodes = [bg] if bg is not None else []
    for sh in layer.shapes:
        node = sh._element
        if sh.is_placeholder or sh.shape_type == MSO_SHAPE_TYPE.TEXT_BOX or node.tag not in (qn("p:sp"), qn("p:pic"), qn("p:grpSp")):
            continue
        if node.xpath(".//a:t[normalize-space()]|.//p:ph|.//p:graphicFrame|.//a:fld"):
            continue
        if cover_size and node.xpath("self::p:pic|.//p:pic"):
            if sh.width < .9 * cover_size[0] or sh.height < .9 * cover_size[1]:
                continue
        nodes.append(node)
    next_id = layout.shapes._next_shape_id
    for node in nodes:
        item = deepcopy(node)
        for n in item.xpath(".//a:hlinkClick|.//a:hlinkHover|.//a:extLst|.//p:extLst"):
            n.getparent().remove(n)
        if item.xpath(".//@r:id|.//@r:link"):
            continue
        for n in item.xpath(".//p:cNvPr"):
            n.attrib.clear()
            n.set("id", str(next_id))
            n.set("name", f"Decoration {next_id}")
            next_id += 1
        for n in item.xpath(".//*[@r:embed]"):
            rel = layer.part.rels[n.get(qn("r:embed"))]
            if rel.reltype != RT.IMAGE or rel.is_external:
                break
            _, rid = layout.part.get_or_add_image_part(BytesIO(rel.target_part.blob))
            n.set(qn("r:embed"), rid)
        else:
            if node is bg:
                old = layout._element.cSld.find(qn("p:bg"))
                if old is not None:
                    layout._element.cSld.remove(old)
                layout._element.cSld.insert(0, item)
            else:
                layout.shapes._spTree.insert_element_before(item, "p:extLst")


def _style(frames):
    """Weight by visible text, so a split run or a short bold label gets no extra vote."""
    votes = Counter()
    fonts = {"a:latin": Counter(), "a:ea": Counter()}
    for tf in frames:
        for p in tf.paragraphs:
            for r in p.runs:
                if not r.text.strip() or r.font.name in ("Cambria Math", "Symbol", "Wingdings"):
                    continue
                attrs = {}
                level = f"a:lvl{p.level + 1}pPr"
                for node in tf._txBody.xpath(f"./a:lstStyle/{level}/a:defRPr") + \
                        p._p.xpath("./a:pPr/a:defRPr") + r._r.xpath("./a:rPr"):
                    for key in ("sz", "b", "i", "cap"):
                        if key in node.attrib:
                            attrs[key] = node.get(key)
                    for tag in ("a:latin", "a:ea", "a:solidFill"):
                        child = node.find(qn(tag))
                        if child is not None:
                            attrs[tag] = etree.tostring(child, with_tail=False)
                for tag, counts in fonts.items():
                    font = attrs.pop(tag, None)
                    weight = sum((ord(c) > 255) == (tag == "a:ea") for c in r.text if c.isalpha())
                    if font or weight:
                        counts[font] += weight or 1
                votes[(tuple(sorted(attrs.items())), p.line_spacing, p.space_before,
                       p.space_after, p.alignment)] += len(r.text.strip())
    if not votes:
        return {}
    (attrs, line, before, after, align), _ = votes.most_common(1)[0]
    attrs = dict(attrs)
    for tag, counts in fonts.items():
        if counts and (font := counts.most_common(1)[0][0]):
            attrs[tag] = font
    size = int(attrs.pop("sz")) / 100 if "sz" in attrs else None
    attrs = {k: etree.fromstring(v) if k.startswith("a:") else v for k, v in attrs.items()}
    return dict(attrs=attrs, size=size,
                line=line, before=before, after=after, align=align)


def apply(p, style):
    if not style:
        return
    for key, prop in (("line", "line_spacing"), ("before", "space_before"),
                      ("after", "space_after"), ("align", "alignment")):
        if style[key] is not None and (key != "align" or p.alignment is None):
            setattr(p, prop, style[key])
    for run in p.runs:
        rp = run._r.get_or_add_rPr()
        for key, val in style["attrs"].items():
            if key == "a:solidFill":
                rp.insert(0, deepcopy(val))
            elif key in ("a:latin", "a:ea"):
                if run.font.name != "Cambria Math":
                    rp.append(deepcopy(val))
            elif key not in rp.attrib:
                rp.set(key, val)


def _heading(sh, target):
    if sh._base_placeholder is not None:
        _placeholder(sh._base_placeholder, target)
    for k in ("left", "top", "width", "height"):
        value = getattr(sh, k)
        if value is not None and (value > 0 or k in ("left", "top")):
            setattr(target, k, value)
    body = target.text_frame._txBody.bodyPr
    body.attrib.update(sh.text_frame._txBody.bodyPr.attrib)
    return _style([sh.text_frame])


def load(path, deck):
    src = Presentation(str(path))
    covers, slides = [], []
    for s in src.slides:
        (covers if s.slide_layout._element.get("type") == "title" else slides).append(s)
    if not covers and not slides:
        return {}
    prs = deck.prs
    prs.slide_width, prs.slide_height = src.slide_width, src.slide_height
    titles = [s for s in slides if s.shapes.title is not None and s.shapes.title.text.strip()]
    layouts = Counter(s.slide_layout.part for s in titles or slides or covers)
    layout = layouts.most_common(1)[0][0].slide_layout
    master = layout.slide_master
    dst = prs.slide_master
    _copy_style(master._element, dst._element, ("p:clrMap", "p:txStyles"))
    dst.part.part_related_by(RT.THEME).blob = master.part.part_related_by(RT.THEME).blob
    for ph in dst.placeholders:
        other = master.placeholders.get(ph.placeholder_format.type)
        if other is not None:
            _placeholder(other, ph)
    styles = {}
    for role, sample, name in (("cover", covers[:1], "제목 슬라이드"),
                               ("title", [s for s in titles if s.slide_layout == layout], "제목만")):
        if not sample:
            continue
        s = sample[0]
        target = deck.layouts[name]
        if s.slide_layout._element.get("showMasterSp") != "0":
            _decorations(s.slide_layout.slide_master, target)
        _decorations(s.slide_layout, target)
        if role == "cover":
            _decorations(s, target, (src.slide_width, src.slide_height))
            sub = next((ph for ph in s.placeholders if ph.placeholder_format.type == PH.SUBTITLE), None)
            if sub is not None:
                styles["date"] = _heading(sub, target.placeholders.get(1))
        if s.shapes.title is not None:
            styles[role] = _heading(s.shapes.title, target.placeholders.get(0))
    boxes, cells = [], []
    for slide in slides:
        for sh in slide.shapes:
            if sh.has_table:
                cells.extend(c.text_frame for c in sh.table.iter_cells())
            elif sh.has_text_frame and sh.text.strip() and (not sh.is_placeholder or
                    sh.placeholder_format.type in (PH.BODY, PH.OBJECT)):
                boxes.append(sh.text_frame)
    styles["body"] = _style(boxes)
    styles["table"] = _style(cells)
    return styles
