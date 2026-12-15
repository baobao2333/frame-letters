import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import letters


class ProjectTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "Film 空间"
        self.sheet = Path(tmp.name) / "cues.csv"

    def write(self, *rows, extended=False):
        with self.sheet.open("w", encoding="utf-8-sig", newline="") as out:
            writer = csv.writer(out)
            writer.writerow(letters.COLUMNS if extended else letters.COLUMNS[:6])
            writer.writerows(rows)
        return letters.read_cues(self.sheet)

    def test_rounds_preserve_correspondence(self):
        first = letters.init(self.root)
        self.assertEqual(first.name, "r001")
        guide = self.root / "production.md"
        self.assertEqual(guide.read_bytes(), (letters.TEMPLATES / guide.name).read_bytes())
        guide.write_text("project notes", encoding="utf-8")
        reply = first / "02-reply.md"
        reply.write_text("keep", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            letters.init(self.root)
        (first.parent / "r010").mkdir()
        latest = letters.new_round(self.root)
        self.assertEqual(latest.name, "r011")
        self.assertEqual(guide.read_text(encoding="utf-8"), "project notes")
        self.assertNotEqual((latest / reply.name).read_text(encoding="utf-8"), "keep")
        self.assertEqual(reply.read_text(), "keep")
        with self.assertRaisesRegex(ValueError, "empty"):
            letters.read_cues(first / "cues.csv")

    def test_times(self):
        self.assertEqual(letters.milliseconds("01:00:01.03"), 3601030)
        self.assertEqual(letters.milliseconds("60:01.030"), 3601030)
        self.assertEqual(letters.milliseconds("00:00.5"), 500)
        for invalid in ("00:60", "00:60:01", "-1:03", "4.2", "00:02.0001", ""):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                letters.milliseconds(invalid)

    def test_nonchronological_and_independent_ranges(self):
        cues = self.write(["00:04", "00:12", "Second", "", "", "", "01:30", "01:35"],
                          ["00:00", "00:08", "First", "", "", "", "", ""], extended=True)
        self.assertEqual(cues[0]["ranges"], [[4000, 12000], [90000, 95000]])
        self.assertEqual(cues[1]["ranges"], [[0, 8000], [0, 8000]])

    def test_invalid_rows_report_location(self):
        for row in (["00:02", "00:02", "X", "", "", ""],
                    ["00:01", "00:00", "X", "", "", ""],
                    ["00:00", "00:05", " ", "", "", ""],
                    ["00:00", "00:05", "X"],
                    ["00:00", "00:05", "X", "", "", "", "extra"]):
            with self.subTest(row=row), self.assertRaisesRegex(ValueError, "csv:2"):
                self.write(row)
        with self.assertRaisesRegex(ValueError, "csv:2"):
            self.write(["00:00", "00:01", "X", "", "", "", "00:02", ""], extended=True)

    def test_board_safe_serialization_and_no_clobber(self):
        attack = '</script><img src=x onerror="alert(1)">, quotes\nand lines'
        cues = self.write(["00:00", "00:03", attack, "", "", ""])
        output = self.sheet.with_suffix(".html")
        (output.parent / "A.mp4").touch()
        letters.board(self.sheet, cues, output)
        html = output.read_text(encoding="utf-8")
        self.assertNotIn(attack, html)
        self.assertNotIn(str(output.parent), html)
        raw = html.split('id="project">', 1)[1].split("</script>", 1)[0]
        data = json.loads(raw)
        self.assertEqual(data["cues"][0]["focus"], attack)
        self.assertEqual(data["players"], ["A.mp4", None])
        with self.assertRaises(FileExistsError):
            letters.board(self.sheet, cues, output)
        with self.assertRaises(ValueError):
            letters.board(self.sheet, cues, self.sheet)

    def test_shipped_sheets(self):
        for path in (letters.BASE / "examples").glob("*/cues.csv"):
            with self.subTest(path=path):
                self.assertTrue(letters.read_cues(path))


if __name__ == "__main__":
    unittest.main()
