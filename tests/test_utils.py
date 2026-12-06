"""Tes: Fungsi bantu kecil di utils.py."""

import unittest

from app.utils import clean_domain, format_duration, format_period, is_safe_next, slugify


class UtilsTest(unittest.TestCase):
    def test_slugify(self):
        self.assertEqual(slugify("Bank Central Asia"), "bank-central-asia")
        self.assertEqual(slugify("  !!  "), "item")

    def test_clean_domain(self):
        self.assertEqual(clean_domain("https://www.Tokopedia.com/karier"), "tokopedia.com")
        self.assertEqual(clean_domain("gojek.com"), "gojek.com")
        self.assertEqual(clean_domain("bukan domain"), "")
        self.assertEqual(clean_domain("localhost"), "")

    def test_periode_dan_durasi(self):
        self.assertEqual(format_period("2025-06", "2025-08"), "Jun 2025 – Agu 2025")
        self.assertEqual(format_period("2025-06", None), "Jun 2025 – sekarang")
        self.assertEqual(format_duration("2025-06", "2025-08"), "3 bln")
        self.assertEqual(format_duration("2023-01", "2024-02"), "1 thn 2 bln")

    def test_is_safe_next(self):
        self.assertTrue(is_safe_next("/forum/"))
        self.assertFalse(is_safe_next("https://situs-jahat.example"))
        self.assertFalse(is_safe_next("//situs-jahat.example"))
