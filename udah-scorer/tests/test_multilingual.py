import unittest

from udah_scorer import multilingual as ML
from udah_scorer import trajectory_v3_ultra as core
from udah_scorer.measure import measure_text

RU = ("Совет директоров обсудил искусственный интеллект. Сторонники считают, что искусственный "
      "интеллект снизит расходы. Противники считают, что искусственный интеллект несет риски "
      "утечки данных. Совет директоров решил начать пилотный проект.")
KATA = "ジンコウチノウヲドウニュウスル。ジンコウチノウハリスクガアル。ジンコウチノウノパイロットヲハジメル。"


class Extension(unittest.TestCase):
    def test_presplit_keeps_abbreviations(self):
        out = ML.presplit("Dr. Smith said so. Costs rose! Then what? Fine.")
        self.assertEqual(out, "Dr. Smith said so.\nCosts rose!\nThen what?\nFine.")

    def test_presplit_initialisms_and_no(self):
        self.assertEqual(ML.presplit("The U.S. economy grew. Next sentence follows."),
                         "The U.S. economy grew.\nNext sentence follows.")
        self.assertEqual(ML.presplit("The answer is no. Next sentence follows."),
                         "The answer is no.\nNext sentence follows.")
        self.assertEqual(ML.presplit("See No. 5 for details. Next sentence."),
                         "See No. 5 for details.\nNext sentence.")

    def test_presplit_sentence_endings(self):
        cases = {
            "The museum closes at 5 p.m. The shop stays open.":
                "The museum closes at 5 p.m.\nThe shop stays open.",
            "He moved to the U.S. The family followed.":
                "He moved to the U.S.\nThe family followed.",
            "She works at Acme Inc. The office is in Nitra.":
                "She works at Acme Inc.\nThe office is in Nitra.",
            "The U.S. economy grew. Prices fell.":
                "The U.S. economy grew.\nPrices fell.",
            "We met at 5 p.m. on Friday. Next.":
                "We met at 5 p.m. on Friday.\nNext.",
            "Acme Inc. announced the result. Next.":
                "Acme Inc. announced the result.\nNext.",
            "The answer is no. The rule stays.":
                "The answer is no.\nThe rule stays.",
            "See No. 5 for details. Then stop.":
                "See No. 5 for details.\nThen stop.",
        }
        for text, expected in cases.items():
            self.assertEqual(ML.presplit(text), expected, text)

    def test_extended_english_capitalised_terms(self):
        m = measure_text("Museums preserve history. Museums educate the public. Museums attract visitors.",
                         extended=True)
        self.assertIsNotNone(m["U"]["value"])
        self.assertNotEqual(m["U"]["confidence"], "failed")
        self.assertEqual(m["U"]["provenance"]["n_sentences"], 3)

    def test_cyrillic_is_measured_when_extended(self):
        m = measure_text(RU, extended=True)
        self.assertIsNotNone(m["U"]["value"])
        self.assertNotEqual(m["U"]["confidence"], "failed")
        self.assertEqual(m["D"]["confidence"], "high")
        self.assertEqual(m["A"]["confidence"], "failed")
        self.assertEqual(m["U"]["provenance"]["n_sentences"], 4)

    def test_katakana_terms(self):
        terms = ML.extract_terms_any(ML.presplit(KATA))
        self.assertTrue(any("ジンコウ" in t for t in terms))
        self.assertIsNotNone(measure_text(KATA, extended=True)["U"]["value"])

    def test_extended_values_are_core_values(self):
        split, terms = ML.prepare(RU)
        m = measure_text(RU, extended=True)
        self.assertEqual(m["U"]["value"], core.compute_u(split, terms))
        self.assertEqual(m["D"]["value"], core.compute_d(split, terms))

    def test_default_mode_is_unchanged(self):
        self.assertIsNone(measure_text(RU)["U"]["value"])

    def test_defect_still_reproduces(self):
        # control: the core alone still reads no Cyrillic term and no English full stop
        self.assertEqual(core.extract_terms(RU), [])
        self.assertEqual(len(core.split_sentences("One. Two. Three.")), 1)


if __name__ == "__main__":
    unittest.main()
