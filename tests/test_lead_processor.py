"""Unit tests for automations/lead_processor.py and script_generator.py (offline parts)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "automations"))

import lead_processor as lp  # noqa: E402
import script_generator as sg  # noqa: E402


class NormalizationTests(unittest.TestCase):
    def test_name(self):
        self.assertEqual(lp.normalize_name("  maria   DE la cruz "), "Maria de la Cruz")

    def test_email(self):
        self.assertEqual(lp.normalize_email(" <Foo@Bar.COM> "), "foo@bar.com")

    def test_phone_with_default_country(self):
        self.assertEqual(lp.normalize_phone("612 345 678", "34"), "+34612345678")

    def test_phone_double_zero_prefix(self):
        self.assertEqual(lp.normalize_phone("0034 600 111 222"), "+34600111222")

    def test_phone_too_short(self):
        self.assertEqual(lp.normalize_phone("12"), "")

    def test_disposable_email_is_invalid(self):
        self.assertFalse(lp.is_valid_email("x@mailinator.com"))
        self.assertTrue(lp.is_valid_email("x@example.com"))


class PipelineTests(unittest.TestCase):
    def setUp(self):
        sample = Path(__file__).resolve().parent.parent / "automations" / "examples" / "leads_sample.csv"
        self.rows = lp.read_leads(sample)

    def test_dedup_and_rejections(self):
        clean, rejected = lp.process(self.rows, "34")
        emails = [lead["email"] for lead in clean if lead["email"]]
        self.assertEqual(len(emails), len(set(emails)))
        reasons = {r["reject_reason"] for r in rejected}
        self.assertIn("duplicate email", reasons)
        self.assertIn("invalid or disposable email", reasons)

    def test_spam_is_cold_and_sorted_desc(self):
        clean, _ = lp.process(self.rows, "34")
        scores = [lead["score"] for lead in clean]
        self.assertEqual(scores, sorted(scores, reverse=True))
        spam = next(lead for lead in clean if "spam-example" in lead["email"])
        self.assertEqual(spam["label"], "COLD")

    def test_high_intent_lead_is_hot(self):
        clean, _ = lp.process(self.rows, "34")
        maria = next(lead for lead in clean if lead["email"] == "maria.lopez@example.com")
        self.assertEqual(maria["label"], "HOT")


class ScriptGeneratorTests(unittest.TestCase):
    def test_parse_json_with_fences(self):
        text = '```json\n{"title":"t","script":"s","description":"d","hashtags":["a"]}\n```'
        self.assertEqual(sg.parse_json_answer(text)["title"], "t")

    def test_parse_json_missing_key(self):
        with self.assertRaises(ValueError):
            sg.parse_json_answer('{"title":"t"}')

    def test_offline_content(self):
        item = sg.offline_content("Hello World", "tiktok", "en")
        self.assertEqual(item.source, "offline")
        self.assertTrue(item.hashtags[0].startswith("#"))

    def test_slugify(self):
        self.assertEqual(sg.slugify("¡Hola, Mundo! 2026"), "hola-mundo-2026")


if __name__ == "__main__":
    unittest.main()
