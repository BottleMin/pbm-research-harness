"""Exercise the optional PPTX helpers without a user template, PowerPoint or network."""
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

from lxml import etree
from pptx import Presentation
from pptx.enum.text import PP_ALIGN
from pptx.util import Pt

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
