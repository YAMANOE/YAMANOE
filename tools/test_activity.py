"""Run with python -m unittest discover -s tools."""
import unittest
from datetime import date, timedelta
from xml.etree import ElementTree as ET

import activity


class TestRally(unittest.TestCase):
    def setUp(self):
        self.end = date(2028, 3, 1)
        self.first = self.end - timedelta(days=364)
        self.cells = [f'<td data-level="{i % 5}" data-date="{self.first+timedelta(days=i)}"></td>'
                      for i in range(365)]

    def test_leap_year_and_unsorted_cells(self):
        source = ''.join(self.cells[::-1])
        first, levels = activity.Calendar().read(source, self.end)
        self.assertEqual(first, self.first)
        self.assertEqual(levels, '01234'*73)
        svg = activity.render(activity.TEMPLATE.read_text(), first, levels)
        self.assertIn('292 active days', svg)
        self.assertIn('MAR 03, 2027 – MAR 01, 2028', svg)
        self.assertEqual(activity.render(svg, first, levels), svg)
        ET.fromstring(svg)

    def test_partial_stale_and_duplicate_data(self):
        for cells in (self.cells[1:], self.cells+self.cells[:1], [],
                      self.cells[:-1]+[self.cells[-1].replace('level="4"', 'level="8"')]):
            with self.assertRaises(ValueError):
                activity.Calendar().read(''.join(cells), self.end)
        with self.assertRaises(ValueError):
            activity.Calendar().read(''.join(self.cells), self.end + timedelta(days=4))

    def test_empty_and_full_year(self):
        for level, n in [('0', 0), ('4', 365)]:
            mask, floor = activity.tiles(self.first, level*365)
            self.assertEqual(mask.count('M'), 365)
            self.assertIn(activity.COLORS[int(level)], floor)
            self.assertIn(f'{n} active days', activity.footer(self.first, level*365))

    def test_reject_damaged_template(self):
        with self.assertRaises(ValueError):
            activity.render('<svg/>', self.first, '0'*365)
