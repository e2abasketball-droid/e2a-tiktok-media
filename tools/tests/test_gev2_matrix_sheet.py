#!/usr/bin/env python3
"""Test of the sheet with the marks of a jury (tools/gev2/matrix_sheet.py), without films"""
import pathlib, sys, tempfile, unittest

from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from gev2 import compare_final as C, matrix_sheet as M  # noqa: E402


class Sheet(unittest.TestCase):
    def setUp(self):
        self.asked = []
        self.S = {'n': '13', 'title': 'Prueba', 'sub': 'x', 'clips': [['ANTES', 'a.mp4'], ['NUEVO', 'b.mp4']], 'box': [0, 0.1, 1, 0.9],
                  'rows': [{'title': 'Uno · 60 %', 'why': 'porque sí', 'at': [1.0, 2.5], 'marks': [3, 7.5]}, {'title': 'Dos · 40 %', 'why': 'y no', 'at': [3, 4], 'marks': [5, 5]}],
                  'notes': [['Total', '5,0 y 6,5'], ['Cómo', 'a mano']]}

    def take(self, film, t):
        self.asked.append((film, t))
        return Image.new('RGB', (90, 160), '#c08040' if film == 'a.mp4' else '#4080c0')

    def test_a_row_per_criterion_a_column_per_film(self):
        with tempfile.TemporaryDirectory() as d:
            old, C.FINAL = C.FINAL, pathlib.Path(d)
            try:
                M.sheet(self.S, 'm', take=self.take)
                im = Image.open(f'{d}/m.jpg').convert('RGB')
            finally:
                C.FINAL = old
        self.assertEqual(self.asked, [('a.mp4', 1.0), ('b.mp4', 2.5), ('a.mp4', 3), ('b.mp4', 4)])
        self.assertEqual(im.width, 2160)
        left, right = im.getpixel((500, im.height // 3)), im.getpixel((1600, im.height // 3))
        self.assertTrue(left[0] > left[2] and right[2] > right[0], (left, right))         # old film on the left, new one on the right

    def test_a_missing_mark_stops_it(self):
        self.S['rows'][0]['marks'] = [3]
        with self.assertRaises(SystemExit):
            M.sheet(self.S, 'm', take=self.take)


if __name__ == '__main__':
    unittest.main()
