"""Regression tests for the academic and photo workflows."""
import io
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.util import Inches

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from academic_check import check
from academic_profile import profile
from export_pptx_png import parse_only
from image_heavy import deck


class PptzeroTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def test_claim_and_correction(self):
        file = self.folder / "report.pptx"
        doc = Presentation()
        slide = doc.slides.add_slide(doc.slide_layouts[6])
        table = slide.shapes.add_table(4, 2, 0, 0, Inches(6), Inches(3)).table
        values = [("温度 (℃)", "孔隙率 (%)"), ("150", "4.8"), ("200", "2.1"), ("250", "1.4")]
        for row, cells in zip(table.rows, values):
            for cell, value in zip(row.cells, cells):
                cell.text = value
        summary = doc.slides.add_slide(doc.slide_layouts[6])
        box = summary.shapes.add_textbox(0, 0, Inches(7), Inches(1))
        for value, status in [("200", "review"), ("250", "matched")]:
            box.text = f"温度 {value} ℃ 时孔隙率最低"
            doc.save(file)
            report = check(file)
            self.assertEqual(report["status"], status)
            self.assertEqual(report["checks"][0]["expected"], ["250"])
        box.text = "不同温度下的测量结果"
        doc.save(file)
        self.assertEqual(check(file)["status"], "no_matching_claims")
        results = profile(file, "conference")
        self.assertEqual(len(results["references"]), 3)
        self.assertEqual(results["formats"], ["pptx"])

    def test_native_character_spacing(self):
        doc = deck.new_deck()
        frame = deck.txbox(deck.blank(doc), 1, 1, 4, 1)
        run = deck.para(frame, "研究方法", spacing=2, first=True).runs[0]
        props = run._r.rPr
        self.assertEqual(props.get("spc"), "200")
        self.assertIsNone(props.find(deck.qn("a:latin")).get("spc"))

    def test_alpha_is_multiplied_by_rounded_mask(self):
        src = self.folder / "photo.png"
        Image.new("RGBA", (150, 150), (255, 0, 0, 100)).save(src)
        doc = deck.new_deck()
        photo = deck.pic(deck.blank(doc), src, 1, 1, 1, 1, round_px=20)
        with Image.open(io.BytesIO(photo.image.blob)) as image:
            self.assertEqual(image.getpixel((0, 0))[3], 0)
            self.assertEqual(image.getpixel((75, 75))[3], 100)

    def test_page_selection(self):
        self.assertEqual(parse_only("1,3-5,4"), {1, 3, 4, 5})
        for bad in ("", "1,,2", "0", "4-3", "1-1000000000"):
            with self.assertRaises(ValueError):
                parse_only(bad)

