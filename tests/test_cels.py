import importlib.util
import unittest

if importlib.util.find_spec("PIL"):
    from PIL import Image
    from tools.check_cels import inspect_grid


@unittest.skipUnless(importlib.util.find_spec("PIL"), "Optional cel checks require Pillow")
class CelTests(unittest.TestCase):
    def test_green_screen_shared_boundaries_and_permitted_crop(self):
        image = Image.new("RGB", (81, 40), "lime")
        image.paste("navy", (10, 0, 29, 40))
        result = inspect_grid(image, 2, 1, green_gap=176, allow=["bottom"])
        first, last = result["cells"]
        self.assertEqual(first["box"][2], last["box"][0])
        self.assertEqual(last["box"][2], image.width)
        self.assertEqual(first["review"], ["top"])
        self.assertEqual(first["edges"]["bottom"], 19)
        self.assertEqual(last["review"], ["empty"])
        self.assertIsNone(last["bbox"])

    def test_single_strand_touching_edge(self):
        image = Image.new("RGBA", (32, 32))
        image.paste("red", (10, 1, 22, 25))
        self.assertEqual(inspect_grid(image, 1, 1)["review_count"], 0)
        image.putpixel((16, 0), (255, 0, 0, 85))
        self.assertEqual(inspect_grid(image, 1, 1)["cells"][0]["review"], ["top"])

    def test_gutter_and_area_outlier(self):
        image = Image.new("RGBA", (40, 120))
        for y in (0, 40):
            image.paste("red", (8, y + 8, 32, y + 32))
        image.paste("red", (0, 80, 40, 81))
        image.paste("red", (4, 87, 7, 90))
        result = inspect_grid(image, 1, 3, gutter=1)
        self.assertEqual(result["review_count"], 1)
        last = result["cells"][-1]
        self.assertEqual(last["bbox"], (3, 6, 6, 9))
        self.assertEqual(last["review"], ["area"])

    def test_invalid_grid_and_opaque_input(self):
        image = Image.new("RGB", (10, 10))
        with self.assertRaisesRegex(ValueError, "Opaque"):
            inspect_grid(image, 1, 1)
        with self.assertRaisesRegex(ValueError, "gutter"):
            inspect_grid(image, 2, 2, gutter=3)
        with self.assertRaisesRegex(ValueError, "Green gap"):
            inspect_grid(image, 1, 1, green_gap=0)
