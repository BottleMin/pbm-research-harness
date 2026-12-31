"""Exercise the optional PPTX helpers without a user template, PowerPoint or network."""
from pathlib import Path
import os
import sys
import tempfile
import unittest
from zipfile import ZipFile

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "plugins/pbm-research/skills/meeting-presentation"
sys.path.insert(0, str(SKILL / "scripts"))
try:
    import check_deck
    from deck_kit import Deck
    import textbox
finally:
    sys.path.pop(0)


class MeetingPresentation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=REPO)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / "original.pptx"
        self.output = self.root / "copy.pptx"

    def test_template_keeps_layouts_without_identity_or_addins(self):
        with ZipFile(SKILL / "assets/template.pptx") as z:
            for name in z.namelist():
                self.assertFalse(name.startswith(("ppt/media/", "ppt/webextensions/",
                                                  "ppt/notes", "docProps/", "ppt/authors")))
                data = z.read(name).decode()
                self.assertNotIn("@", data)
                self.assertNotIn('TargetMode="External"', data)
            theme = z.read("ppt/theme/theme1.xml").decode()
            self.assertIn("Tahoma", theme)
            self.assertIn("맑은 고딕", theme)
        d = Deck()
        self.assertEqual(len(d.prs.slides), 0)
        self.assertAlmostEqual(d.prs.slide_width / d.prs.slide_height, 16/9, places=4)
        d.cover("Meeting", "2026.12.25")
        d.slide("실험 결과")
        d.save(self.output)
        self.assertEqual(check_deck.check(self.output), ([], []))

    def test_local_example_is_style_only_and_explicit_options_win(self):
        ref = Deck()
        slide = ref.slide("Private title")
        slide.shapes.title.text_frame.paragraphs[0].runs[0].font.size = Pt(29)
        slide.shapes.title.left = Inches(0.7)
        slide.shapes.title.top = Inches(1)
        slide.shapes.title.width = Inches(11.9)
        ref.text(slide, "Private body", x=.7, y=2, size=15)
        box = slide.shapes[-1]
        p = box.text_frame.paragraphs[0]
        p.line_spacing = 1.5
        p.runs[0].font.name = "Verdana"
        from pptx.oxml.ns import qn
        etree.SubElement(p.runs[0]._r.get_or_add_rPr(), qn("a:ea"), typeface="Apple SD Gothic Neo")
        ref.table(slide, [["Private column"], ["1"]], y=3, size=13)
        for row in slide.shapes[-1].table.rows:
            row.cells[0].text_frame.paragraphs[0].runs[0].font.name = "Georgia"
        slide.notes_slide.notes_text_frame.text = "Private notes"
        ref.prs.core_properties.author = "Private author"
        src = self.root / "example.pptx"
        ref.prs.save(src)
        old = src.read_bytes()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            d = Deck()
            self.assertEqual(len(d.prs.slides), 0)
            s = d.slide("New title")
            self.assertEqual(s.shapes.title.text_frame.paragraphs[0].runs[0].font.size, Pt(29))
            self.assertAlmostEqual(s.shapes.title.left / 914400, .7)
            d.text(s, "New 본문 $x$")
            body = s.shapes[-1]
            self.assertGreater(body.top, s.shapes.title.top + s.shapes.title.height)
            para = body.text_frame.paragraphs[0]
            self.assertEqual(para.line_spacing, 1.5)
            self.assertEqual(para.runs[0].font.name, "Verdana")
            self.assertIn("Apple SD Gothic Neo", para.runs[0]._r.xml)
            self.assertEqual(para.runs[-1].font.name, "Cambria Math")
            d.replace_text(body, "Replaced")
            self.assertEqual(body.text_frame.paragraphs[0].runs[0].font.name, "Verdana")
            d.table(s, [["Label"], ["2"]], y=3)
            r = s.shapes[-1].table.cell(0, 0).text_frame.paragraphs[0].runs[0]
            self.assertEqual((r.font.name, r.font.size), ("Georgia", Pt(13)))
            d.text(s, "Override", x=1, y=5, w=5, size=17)
            self.assertEqual(s.shapes[-1].text_frame.paragraphs[0].runs[0].font.size, Pt(17))
            d.save(self.output)
            self.assertFalse(check_deck.check(self.output)[0])
            self.assertEqual(len(Deck.open(src).prs.slides), 1)
            other = Deck(example=False)
            self.assertEqual(other.slide("Default").shapes.title.text_frame.paragraphs[0].runs[0].font.size, Pt(24))
            with self.assertRaises(FileNotFoundError):
                Deck(example="missing.pptx")
        finally:
            os.chdir(cwd)
        self.assertEqual(src.read_bytes(), old)
        with ZipFile(self.output) as z:
            self.assertFalse(any(b"Private" in z.read(name) for name in z.namelist()))
        self.assertEqual(len(Presentation(self.output).slides), 1)

    def test_example_inherits_cover_image_but_never_body_photos(self):
        ref = Deck()
        cover = ref.cover("Private cover", "Private date")
        pic = self.root / "cover.png"
        Image.new("RGB", (160, 90), "navy").save(pic)
        cover.shapes.add_picture(str(pic), 0, 0, ref.prs.slide_width, ref.prs.slide_height)
        slide = ref.slide("Private result")
        Image.new("RGB", (160, 90), "red").save(pic)
        slide.shapes.add_picture(str(pic), 0, 0, ref.prs.slide_width, ref.prs.slide_height)
        ref.save(self.source)
        d = Deck(example=self.source)
        d.cover("New cover", "New date")
        d.slide("New result")
        d.save(self.output)
        with ZipFile(self.output) as z:
            self.assertEqual(len([n for n in z.namelist() if n.startswith("ppt/media/")]), 1)
            self.assertFalse(any(b"Private" in z.read(n) for n in z.namelist()))

    def test_example_mixed_scripts_and_header_clearance(self):
        from pptx.oxml.ns import qn
        ref = Deck()
        slide = ref.slide("Test")
        layout = slide.slide_layout
        layout.shapes._spTree.append(slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, ref.prs.slide_width, Inches(1.4))._element)
        ref.text(slide, "English text", y=2)
        para = slide.shapes[-1].text_frame.paragraphs[0]
        para.runs[0].font.name = "Verdana"
        run = para.add_run()
        run.text = "한글"
        etree.SubElement(run._r.get_or_add_rPr(), qn("a:ea"), typeface="Batang")
        ref.save(self.source)
        d = Deck(example=self.source)
        s = d.slide("Test")
        d.text(s, "Hello 안녕")
        self.assertIn("Batang", s.shapes[-1]._element.xml)
        self.assertIn("Verdana", s.shapes[-1]._element.xml)
        self.assertGreater(s.shapes[-1].top, Inches(1.4))

    def test_example_color_is_allowed_only_when_matched(self):
        from pptx.dml.color import RGBColor
        ref = Deck()
        slide = ref.slide("Title")
        ref.text(slide, "Styled")
        slide.shapes[-1].text_frame.paragraphs[0].runs[0].font.color.rgb = RGBColor(20, 40, 60)
        ref.save(self.source)
        d = Deck(example=self.source)
        s = d.slide("New")
        d.text(s, "Body")
        d.save(self.output)
        self.assertTrue(check_deck.check(self.output, example=False)[0])
        self.assertFalse(check_deck.check(self.output, example=self.source)[0])

    def test_example_line_spacing_keeps_alignment_checks(self):
        d = Deck()
        s = d.slide("Test")
        d.text(s, "Sample", x=1, y=2, w=5, size=14)
        box = s.shapes[-1]
        box.text_frame.paragraphs[0].line_spacing = 1.5
        textbox.refit(box)
        d.save(self.output)
        for y, expected in ((158, False), (149, True)):
            image = Image.new("RGB", (960, 540), "white")
            image.paste("black", (80, y, 120, y+12))
            image.save(self.root / "slide-1.png")
            _, review = check_deck.check(self.output, self.root)
            self.assertEqual(any("세로 정렬" in warning for warning in review), expected)

    def test_editable_short_deck_without_required_sections(self):
        d = Deck()
        s = d.slide("위치 오차")
        y = d.text(s, "# 계산 조건\n- 400 mm/s\n> 등속 운동 가정\n=> **40 mm** 보정")
        d.table(s, [["조건", "오차 (mm)"], ["A", "−8"], ["B", "+8"]], y=y + 0.4)
        d.save(self.output)
        self.assertEqual(check_deck.check(self.output), ([], []))
        s = Presentation(self.output).slides[0]
        self.assertFalse(s.has_notes_slide)
        box = s.shapes[1]
        self.assertFalse(textbox.problems(box))
        self.assertEqual(len(box.text_frame.paragraphs), 3)
        self.assertIn("⇒", box._element.xml)
        self.assertEqual(s.shapes[2].table.cell(1, 1).text_frame.paragraphs[0].alignment, PP_ALIGN.CENTER)

    def test_single_column_body_and_optional_sentence_highlight(self):
        d = Deck()
        result = "지연 편차가 20 ms일 때 허용 오차를 초과함"
        for emphasis in (False, True):
            s = d.slide("위치 오차")
            y = d.text(s, f"=={result}==" if emphasis else result, size=18)
            d.text(s, "**계산 조건**  등속 400 mm/s\n**허용 오차**  ±5 mm", y=y + 0.25)
        d.save(self.output)
        for i, s in enumerate(Presentation(self.output).slides):
            lead, body = [sh for sh in s.shapes if textbox.is_plain_text(sh)]
            self.assertEqual((lead.left, lead.width), (body.left, body.width))
            self.assertEqual(len(body.text_frame.paragraphs), 2)
            marked = s._element.xpath(".//a:r[a:rPr/a:highlight]/a:t")
            self.assertEqual([t.text for t in marked], [result] if i else [])
        self.assertEqual(check_deck.check(self.output), ([], []))

    def test_body_spacing_and_topic_boundaries_survive_save_and_edit(self):
        d = Deck()
        slide = d.slide("실험 결과")
        y = d.text(slide, "**학습**  조건별 1회\n**평가**  동일한 영상")
        y = d.text(slide, "==판단 근거는 오검출률 초과==", y=y, size=18)
        d.text(slide, "후속 검증은 새 평가 세트에서 진행", y=y)
        d.save(self.source)
        d = Deck.open(self.source)
        conditions, decision, followup = list(d.prs.slides[0].shapes)[1:]
        self.assertEqual(len(conditions.text_frame.paragraphs), 2)
        self.assertEqual(followup.text, "후속 검증은 새 평가 세트에서 진행")
        for box in (conditions, decision, followup):
            for p in box.text_frame.paragraphs:
                self.assertEqual((p.line_spacing, p.space_before, p.space_after), (1.0, Pt(0), Pt(4)))
        self.assertAlmostEqual(conditions.height, Pt(2 * (16 * textbox.LINE + 4)) + 2 * textbox.IN_Y, delta=2)
        p = conditions.text_frame.paragraphs[1]
        p.line_spacing, p.space_before, p.space_after = 1.25, Pt(3), Pt(0)
        d.replace_text(conditions, "학습 수정\n평가 수정")
        d.save(self.output)
        saved = Presentation(self.output).slides[0].shapes[1]
        self.assertEqual([(p.line_spacing, p.space_before, p.space_after) for p in saved.text_frame.paragraphs],
                         [(1.0, Pt(0), Pt(4)), (1.25, Pt(3), Pt(0))])
        self.assertFalse(textbox.problems(saved))

    def test_report_highlight_is_editable_and_local_to_the_result(self):
        d = Deck()
        s = d.slide("위치 오차")
        d.text(s, "=> 지연 편차 20 ms에서 ==허용 오차 초과== (8 mm)")
        d.save(self.source)
        d = Deck.open(self.source)
        box = d.prs.slides[0].shapes[1]
        self.assertEqual(box.text, "지연 편차 20 ms에서 허용 오차 초과 (8 mm)")
        self.assertTrue(textbox.is_plain_text(box))
        self.assertFalse(box._element.xpath("./p:spPr/a:solidFill"))
        marked = box._element.xpath(".//a:r[a:rPr/a:highlight/a:srgbClr[@val='FFFF00']]/a:t")
        self.assertEqual([t.text for t in marked], ["허용 오차 초과"])
        self.assertEqual(check_deck.check(self.source), ([], []))
        d.replace_text(box, "변수 x == y 조건에서 ==8 mm== 편차")
        d.save(self.output)
        edited = Presentation(self.output).slides[0].shapes[1]
        self.assertEqual(edited.text, "변수 x == y 조건에서 8 mm 편차")
        self.assertEqual([t.text for t in edited._element.xpath(".//a:r[a:rPr/a:highlight]/a:t")], ["8 mm"])
        self.assertEqual(check_deck.check(self.output), ([], []))

    def test_footnotes_fail_but_bottom_body_text_is_allowed(self):
        for name, label, size in (("legacy", "가상 데이터 예시", 11),
                                  ("label", "각주: 자료 출처", 16),
                                  ("normal", "후속 검증 제안", 16)):
            with self.subTest(name=name):
                d = Deck()
                d.text(d.slide("결과"), label, y=6.83, size=size)
                path = self.root / f"{name}.pptx"
                d.save(path)
                fix, _ = check_deck.check(path)
                if name == "normal":
                    self.assertEqual(fix, [])
                else:
                    self.assertTrue(any("각주" in m for m in fix))

    def test_legacy_question_box_prompts_review(self):
        d = Deck()
        d.text(d.slide("실험 결과"), "조건을 변경할지?", fill="F2F2F2")
        d.save(self.source)
        _, review = check_deck.check(self.source)
        self.assertTrue(any("회색" in m for m in review))
        self.assertFalse(any("형광펜" in m for m in review))
        self.assertTrue(any("의문형" in m for m in review))
        d = Deck.open(self.source)
        box = d.prs.slides[0].shapes[1]
        d.replace_text(box, "==고정 조건에서 오차 증가==")
        d.save(self.output)
        self.assertTrue(textbox.is_plain_text(Presentation(self.output).slides[0].shapes[1]))
        self.assertEqual(check_deck.check(self.output), ([], []))

    def test_height_alone_is_detected_in_both_checks_and_refit(self):
        for change in (-60, 80):
            with self.subTest(change=change):
                d = Deck()
                s = d.slide("시험")
                d.text(s, "# 표본\n- 첫째\n- 둘째\n- 셋째\n=> 비교")
                box = s.shapes[-1]
                self.assertFalse(textbox.problems(box))
                original = (box.left, box.top, box.width, box.height, box.text)
                box.height += Pt(change)
                self.assertFalse(textbox.format_problems(box))
                source = self.root / f"{change}.pptx"
                dest = self.root / f"{change}-fixed.pptx"
                d.save(source)
                label = f"{abs(change)}pt"
                self.assertIn(label, textbox.check(source)[0][2][0])
                fix, review = check_deck.check(source)
                self.assertFalse(fix)
                self.assertTrue(any(label in msg for msg in review))
                self.assertEqual(textbox.repair(source, dest)["글상자"], 1)
                repaired = Presentation(dest).slides[0].shapes[-1]
                self.assertEqual((repaired.left, repaired.top, repaired.width, repaired.height, repaired.text), original)
                self.assertFalse(textbox.check(dest))
                self.assertEqual(check_deck.check(dest), ([], []))

    def test_small_rounding_difference_is_ignored(self):
        d = Deck()
        s = d.slide("측정")
        d.text(s, "결과")
        s.shapes[-1].height += Pt(2)
        d.save(self.source)
        self.assertEqual(textbox.check(self.source), [])

    def test_notes_detected_and_removed_only_from_copies(self):
        d = Deck()
        s = d.slide("실험")
        s.notes_slide.notes_text_frame.text = "private note"
        d.prs.save(self.source)
        original = self.source.read_bytes()
        self.assertTrue(any("노트" in m for m in check_deck.check(self.source)[0]))
        opened = Deck.open(self.source)
        opened.save(self.output)
        repaired = self.root / "repaired.pptx"
        textbox.repair(self.source, repaired)
        for dest in (repaired, self.output):
            self.assertFalse(Presentation(dest).slides[0].has_notes_slide)
            with ZipFile(dest) as z:
                self.assertFalse(any("notesSlides/" in name for name in z.namelist()))
        with self.assertRaises(FileExistsError):
            opened.save(self.source)
        self.assertEqual(self.source.read_bytes(), original)

    def test_notes_in_alternate_content(self):
        d = Deck()
        s = d.slide("결과")
        notes = s.notes_slide
        notes.notes_text_frame.text = "hidden"
        body = next(sh._element for sh in notes.shapes if sh.text == "hidden")
        tree = body.getparent()
        mc = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
        wrapper = etree.SubElement(tree, mc + "AlternateContent")
        etree.SubElement(wrapper, mc + "Fallback").append(body)
        self.assertTrue(check_deck.has_notes(s))

    def test_text_replacement_preserves_shape_and_slide_order(self):
        d = Deck()
        d.slide("결과")
        s = d.slide("후속 검증")
        d.text(s, "기존 본문")
        d.save(self.source)
        d = Deck.open(self.source)
        s = d.prs.slides[1]
        box = s.shapes[-1]
        d.replace_text(box, "# 변경\n- 새로운 본문")
        d.save(self.output)
        deck = Presentation(self.output)
        self.assertEqual([slide.shapes.title.text for slide in deck.slides], ["결과", "후속 검증"])
        self.assertNotIn("sectionLst", deck.part._element.xml)
        saved = deck.slides[1].shapes[-1]
        self.assertEqual(saved.text, "변경\n새로운 본문")
        self.assertEqual(saved.shape_id, box.shape_id)
        self.assertEqual(textbox.check(self.output), [])
        self.assertEqual(check_deck.check(self.output), ([], []))

    def raw_box(self, wrap="square", vert=None, align=None):
        d = Deck()
        box = d.slide("시험").shapes.add_textbox(Inches(4), Inches(2), Inches(2), Inches(1))
        box.text_frame.text = "이동 물체의 픽업 위치 오차를 측정한 결과를 비교"
        p = box.text_frame.paragraphs[0]
        p.runs[0].font.size = Pt(16)
        p.alignment = align
        body = textbox.body_pr(box)
        body.set("wrap", wrap)
        body.set("anchor", "ctr")
        if vert:
            body.set("vert", vert)
        return d, box

    def test_repair_keeps_unwrapped_text_on_one_line_inside_its_box(self):
        for i, align in enumerate((None, PP_ALIGN.CENTER, PP_ALIGN.RIGHT)):
            with self.subTest(align=align):
                d, box = self.raw_box("none", align=align)
                source, dest = self.root / f"n{i}.pptx", self.root / f"n{i}-fixed.pptx"
                d.save(source)
                textbox.repair(source, dest)
                saved = Presentation(dest).slides[0].shapes[-1]
                self.assertEqual(textbox.body_pr(saved).get("wrap"), "none")
                self.assertGreater(saved.width, Inches(4))  # 25 glyphs at 16 pt cannot fit in 2 in
                self.assertLess(saved.height, Pt(16 * 2))   # one line plus insets
                edge = {None: lambda b: b.left, PP_ALIGN.CENTER: lambda b: b.left + b.width / 2,
                        PP_ALIGN.RIGHT: lambda b: b.left + b.width}[align]
                self.assertAlmostEqual(edge(saved), edge(box), delta=2)
                self.assertAlmostEqual(saved.top + saved.height / 2, box.top + box.height / 2, delta=2)
                self.assertEqual(textbox.check(dest), [])

    def test_replacing_unwrapped_text_wraps_in_the_original_width(self):
        d, box = self.raw_box("none")
        width = box.width
        d.replace_text(box, "새 본문이 원래 상자의 폭 안에서 줄바꿈되는지 확인")
        self.assertEqual(textbox.body_pr(box).get("wrap"), "square")
        self.assertEqual(box.width, width)
        self.assertGreater(box.height, Pt(16 * 2))

    def test_merge_with_wrapping_body_keeps_wrapping(self):
        d, box = self.raw_box("none")
        box.text_frame.text = "가" * 9
        box.text_frame.paragraphs[0].runs[0].font.size = Pt(16)
        textbox.normalize(box)
        slide = d.prs.slides[0]
        d.text(slide, "본문은 상자 폭에 맞춰 여러 줄로 나뉘어야 한다", x=4, y=3, w=box.width / 914400)
        self.assertEqual(textbox.merge_columns(slide), 1)
        self.assertEqual(textbox.body_pr(box).get("wrap"), "square")
        self.assertEqual(len(box.text_frame.paragraphs), 2)
        self.assertFalse(textbox.problems(box))

    def test_vertical_text_is_left_untouched(self):
        d, box = self.raw_box(vert="vert270")
        box.width, box.height = Inches(0.5), Inches(4)
        original = etree.tostring(box._element)
        d.save(self.source)
        self.assertEqual(textbox.check(self.source), [])
        self.assertEqual(check_deck.check(self.source), ([], []))
        self.assertEqual(textbox.repair(self.source, self.output)["글상자"], 0)
        self.assertEqual(etree.tostring(Presentation(self.output).slides[0].shapes[-1]._element), original)

    def test_replaced_text_never_leaves_an_autosized_box_behind(self):
        for text, wrap in (("- 조금 더 긴 새 본문", "none"), ("이 문장은 화면 오른쪽 끝을 넘을 만큼 길다 " * 5, "square")):
            with self.subTest(wrap=wrap):
                d, box = self.raw_box("none")
                textbox.normalize(box)
                left = box.left
                d.replace_text(box, text)
                self.assertEqual(textbox.body_pr(box).get("wrap"), wrap)
                self.assertEqual(box.left, left)
                self.assertLessEqual(box.left + box.width, d.prs.slide_width)
                self.assertEqual(textbox.problems(box), [])

    def test_text_wider_than_an_unwrapped_box_is_detected_and_repaired(self):
        d, box = self.raw_box("none")
        textbox.normalize(box)
        width, box.width = box.width, Inches(1)
        d.save(self.source)
        self.assertTrue(any("폭보다" in m for m in check_deck.check(self.source)[1]))
        textbox.repair(self.source, self.output)
        self.assertAlmostEqual(Presentation(self.output).slides[0].shapes[-1].width, width, delta=2)
        self.assertEqual(textbox.check(self.output), [])

    def test_text_in_an_invisible_shape_is_repaired_without_changing_color(self):
        d = Deck()
        s = d.slide("시험")
        for visible in (False, True):
            box = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1), Inches(2 + 2 * visible), Inches(5), Inches(1))
            box.text_frame.text = "도형에 넣은 글"
            box.text_frame.paragraphs[0].runs[0].font.size = Pt(16)
            if not visible:
                box.fill.background()
                box.line.fill.background()
        d.save(self.source)
        self.assertEqual(textbox.repair(self.source, self.output)["글상자"], 1)
        _, hidden, visible = Presentation(self.output).slides[0].shapes
        self.assertIn('<a:schemeClr val="lt1"/>', hidden._element.xml)  # set by the shape style before
        self.assertNotIn("p:style", hidden._element.xml)
        self.assertIn("p:style", visible._element.xml)

    def test_repair_keeps_rotated_text_in_place(self):
        d, box = self.raw_box()
        box.rotation = 270
        # The text strip is centered in the box, so the box center is where the text is seen.
        center = box.left + box.width / 2, box.top + box.height / 2
        d.save(self.source)
        textbox.repair(self.source, self.output)
        saved = Presentation(self.output).slides[0].shapes[-1]
        self.assertAlmostEqual(saved.left + saved.width / 2, center[0], delta=2)
        self.assertAlmostEqual(saved.top + saved.height / 2, center[1], delta=2)
        d, box = self.raw_box()
        textbox.body_pr(box).set("anchor", "t")
        textbox.normalize(box)
        box.rotation = 90  # The first line is now at the right edge of the visible box.
        edge = box.left + box.width / 2 + box.height / 2
        d.replace_text(box, "첫째\n둘째\n셋째\n넷째")
        self.assertAlmostEqual(box.left + box.width / 2 + box.height / 2, edge, delta=2)

    def test_line_breaks_notes_after_a_gap_and_nested_marks_are_kept(self):
        d = Deck()
        s = d.slide("시험")
        d.table(s, [["지난 논의", "값"], ["첫째\n둘째", "1.2"], ["셋째", ""]], y=4)
        cell = s.shapes[-1].table.cell(1, 0)
        self.assertEqual([t.text for t in cell._tc.iter(textbox.qn("a:t"))], ["첫째", "둘째"])
        self.assertIn("<a:br", cell._tc.xml)
        d.text(s, "> 먼저 나온 부연\n- 항목\n\n> 표본 3개\n=> **EAD_{ACT} 감소**")
        box = s.shapes[-1]
        self.assertEqual(box.text_frame.text, "→ 먼저 나온 부연\n항목\v→ 표본 3개\n\nEADACT 감소")
        runs = box.text_frame.paragraphs[-1].runs
        self.assertEqual([(r.text, r.font.bold, r._r.rPr.get("baseline")) for r in runs],
                         [("EAD", True, None), ("ACT", True, "-25000"), (" 감소", True, None)])
        d.save(self.output)
        self.assertEqual(check_deck.check(self.output), ([], []))

    def test_objects_outside_the_slide_and_growing_tables_are_reported(self):
        picture = str(self.root / "picture.png")
        Image.new("RGB", (80, 40), "red").save(picture)
        rows = [["조건", "값"], ["A", "1"]]

        def tall(d, s):
            d.table(s, rows, y=6)
            s.shapes[-1].table.cell(1, 0).text_frame.text = "행을 늘리는 긴 설명 " * 60

        for name, build, level, message in (
                ("picture", lambda d, s: d.picture(s, picture, 9, 1, w=8), 0, "화면 밖"),
                ("table", lambda d, s: d.table(s, rows * 15), 0, "화면 밖"),
                ("overlap", lambda d, s: (d.table(s, rows, y=1), d.picture(s, picture, 1, 1, w=3)), 1, "겹침"),
                ("tall", tall, 1, "표 넘침"),
                ("small", lambda d, s: d.table(s, rows, size=6), 1, "[6.0]")):
            with self.subTest(name):
                d = Deck()
                build(d, d.slide("시험"))
                d.save(self.root / f"{name}.pptx")
                self.assertTrue(any(message in m for m in check_deck.check(self.root / f"{name}.pptx")[level]))
        d = Deck()
        d.text(d.slide("두 줄을 넘는 매우 긴 제목 " * 12), "본문")
        d.save(self.source)
        self.assertTrue(any("제목" in m and "겹침" in m for m in check_deck.check(self.source)[1]))

    def test_replacement_preserves_alignment_across_paragraphs(self):
        for align in (PP_ALIGN.CENTER, PP_ALIGN.RIGHT):
            d, box = self.raw_box(align=align)
            x, w = box.left, box.width
            d.replace_text(box, "첫 줄\n둘째 줄")
            self.assertEqual([p.alignment for p in box.text_frame.paragraphs], [align, align])
            self.assertEqual((box.left, box.width), (x, w))
            self.assertFalse(textbox.problems(box))
            box.text_frame.paragraphs[1].alignment = PP_ALIGN.LEFT
            d.replace_text(box, "다시\n바꿈")
            self.assertEqual([p.alignment for p in box.text_frame.paragraphs], [align, PP_ALIGN.LEFT])

    def test_refit_and_repair_use_paragraph_font_and_exact_line_spacing(self):
        d, box = self.raw_box()
        p = box.text_frame.paragraphs[0]
        p.text = "첫 줄\v둘째 줄"
        p.font.size, p.font.bold = Pt(14), True
        p.line_spacing = Pt(28)
        self.assertEqual(textbox.text_height(box), Pt(56))
        center = box.top + box.height / 2
        textbox.normalize(box)
        self.assertAlmostEqual(box.top + box.height / 2, center, delta=2)
        self.assertEqual(box.height, Pt(56) + 2 * textbox.IN_Y)
        self.assertTrue(all(r.font.size == Pt(14) and r.font.bold for r in p.runs))
        p.line_spacing = 1.0
        self.assertAlmostEqual(textbox.text_height(box), 2 * Pt(14) * textbox.LINE, delta=2)

    def test_replacement_retains_fixed_spacing_and_height(self):
        d, box = self.raw_box(align=PP_ALIGN.RIGHT)
        p = box.text_frame.paragraphs[0]
        p.line_spacing = Pt(28)
        d.replace_text(box, "정렬\n검사")
        self.assertEqual([p.line_spacing for p in box.text_frame.paragraphs], [Pt(28)] * 2)
        self.assertEqual(box.height, Pt(56) + 2 * textbox.IN_Y)

    def test_math_is_editable_cambria_without_changing_surrounding_text(self):
        d = Deck()
        s = d.slide("수식 예시")
        d.text(s, "정의 **$x_{i} + y^{2}$** 비교")
        d.table(s, [["기호", "값"], ["EAD_{ACT}", "$α = 0.5$"]], y=3)
        d.save(self.output)
        saved = Presentation(self.output).slides[0]
        runs = saved.shapes[1].text_frame.paragraphs[0].runs
        self.assertEqual("".join(r.text for r in runs), "정의 xi + y2 비교")
        self.assertIsNone(runs[0].font.name)
        self.assertIsNone(runs[-1].font.name)
        self.assertTrue(all(r.font.name == "Cambria Math" and r.font.bold for r in runs[1:-1]))
        self.assertEqual([r._r.rPr.get("baseline") for r in runs[1:-1]], [None, "-25000", None, "30000"])
        table = saved.shapes[2].table
        for c in table.rows[1].cells:
            self.assertTrue(all(r.font.name == "Cambria Math" for r in c.text_frame.paragraphs[0].runs))
        self.assertEqual(check_deck.check(self.output), ([], []))

    def test_render_check_reports_blank_korean_and_misplaced_text(self):
        d = Deck()
        s = d.slide("Test")
        d.text(s, "불투명 재질", x=1, y=2, w=5)
        d.save(self.output)
        image = Image.new("RGB", (960, 540), "white")
        frame = self.root / "slide-1.png"
        image.save(frame)
        fix, review = check_deck.check(self.output, self.root)
        self.assertTrue(any("한글" in warning for warning in fix + review))
        # Ink in the opposite corner of a left-aligned box must also be flagged.
        image.paste("black", (305, 150, 409, 165))
        image.save(frame)
        fix, review = check_deck.check(self.output, self.root)
        self.assertTrue(any("정렬" in warning for warning in fix + review))
        frame.unlink()
        fix, _ = check_deck.check(self.output, self.root)
        self.assertTrue(any("렌더" in warning for warning in fix))

    def test_render_check_compares_real_video_poster_and_preserves_media(self):
        import shutil
        import subprocess
        if not shutil.which("ffmpeg"):
            self.skipTest("requires FFmpeg")
        poster, video = self.root / "poster.png", self.root / "test.mp4"
        chart = Image.new("RGB", (640, 360), "white")
        chart.paste("navy", (100, 100, 260, 310))
        chart.save(poster)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(poster), "-pix_fmt", "yuv420p",
                        "-c:v", "libx264", str(video)], check=True)
        d = Deck()
        s = d.slide("Video")
        movie = d.video(s, str(video), str(poster))
        d.save(self.output)
        with ZipFile(self.output) as z:
            media = [z.read(name) for name in z.namelist() if name.startswith("ppt/media/")]
        self.assertIn(poster.read_bytes(), media)
        self.assertIn(video.read_bytes(), media)
        page = Image.new("RGB", (960, 540), "white")
        frame = self.root / "slide-1.png"
        page.save(frame)
        self.assertTrue(any("영상 표지" in err for err in check_deck.check(self.output, self.root)[0]))
        page.paste(chart.resize((round(movie.width.pt), round(movie.height.pt))),
                   (round(movie.left.pt), round(movie.top.pt)))
        page.save(frame)
        self.assertEqual(check_deck.check(self.output, self.root), ([], []))
