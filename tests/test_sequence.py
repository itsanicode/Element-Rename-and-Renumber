# -*- coding: utf-8 -*-
"""Checks that do not require a running Revit session."""
import unittest
from quickmarks_core import sequence


class MarkTests(unittest.TestCase):
    def test_six_heaters(self):
        self.assertEqual(sequence(u"UH-TI-", u"1", 6), [
            u"UH-TI-1", u"UH-TI-2", u"UH-TI-3",
            u"UH-TI-4", u"UH-TI-5", u"UH-TI-6"])

    def test_start(self):
        self.assertEqual(sequence(u"UH-TI-", u"16", 2), [u"UH-TI-16", u"UH-TI-17"])

    def test_empty(self):
        self.assertEqual(sequence(u"UH-TI-", u"1", 0), [])
