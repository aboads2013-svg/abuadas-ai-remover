import os
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import scan as s


def signs(text, strength=None):
    return {f["sign"] for f in s.scan(text)["findings"] if strength in (None, f["strength"])}


class ScanTest(unittest.TestCase):
    def test_leftovers(self):
        for t in (":contentReference[oaicite:0]", "citeturn0search3", "[cite: 2, 6]", "【85†L261-269】",
                  "[web:1]", "[span_1](start_span)", "grok_render_citation_card_json"):
            self.assertIn("chatbot code", signs(t, "strong"), t)
        self.assertIn("chatbot link", signs("https://x.org/?utm_source=chatgpt.com"))
        self.assertIn("unfilled blank", signs("accessed 2026-XX-XX by [Your Name]"))

    def test_arabic_with_and_without_tashkeel(self):
        for t in ("يلعب التمريض دورًا محوريًا", "يلعب التمريض دورا محوريا", "يُعَدّ حجر الزاوية"):
            self.assertIn("inflated importance", signs(t), t)
        self.assertIn("vague authority", signs("يرى الخبراء أن"))
        self.assertIn("negative parallelism", signs("لا يقتصر الأثر على المريض بل يتعداه إلى الأسرة"))
        self.assertIn("chat reply", signs("هل ترغب في أن أضيف"))

    def test_plain_writing_has_no_strong_or_medium(self):
        t = ("We surveyed 312 nursing students in Irbid. Robust standard errors were used. "
             "Anxiety was associated with sleep (r = .31, p < .01).\n"
             "أجرينا مقابلات مع عشرين ممرضة في إربد، وسجلنا كل مقابلة.")
        self.assertEqual(set(), signs(t, "strong") | signs(t, "medium"))

    def test_isbn(self):
        self.assertEqual([], s.bad_isbns("ISBN 978-0-306-40615-7"))
        self.assertEqual(1, len(s.bad_isbns("ISBN 978-0-306-40615-8")))

    def test_compare(self):
        old = "In 312 students, 40% used it (Ali, 2024) https://doi.org/10.1000/abc.1."
        same = s.compare("Of 312 students, 40 % used it (Ali, 2024). 10.1000/ABC.1", old)
        self.assertEqual({"lost": [], "added": [], "check": []}, same)
        d = s.compare("In 321 students, 40% used it.", old)
        self.assertIn("number 312", d["lost"])
        self.assertIn("number 321", d["added"])
        self.assertIn("citation (Ali, 2024)", d["lost"])
        self.assertIn("DOI 10.1000/abc.1", d["lost"])

    def test_compare_small_changes(self):
        for old, new in (("r = .34", "r = .43"), ("p = .04", "p = .004"), ("r = -0.45", "r = 0.45"),
                         ("شملت الدراسة 90 ممرضة و45 طبيبًا", "شملت الدراسة 90 ممرضة و54 طبيبًا"),
                         ("Ali (2024) found", "Omar (2024) found")):
            d = s.compare(new, old)
            self.assertTrue(d["lost"] and d["added"], (old, new))

    def test_compare_meaning(self):
        for old, new in (("It may be linked to stress.", "It is linked to stress."),
                         ("Raters were not blinded.", "Raters were blinded."),
                         ("Sleep was associated with stress.", "Sleep caused stress."),
                         ("They took 5 mg.", "They took 5 g."), ("p < .05", "p > .05"),
                         ("He said \"I never slept well\".", "He said \"I rarely slept well\"."),
                         ("Scores were 12 in group A and 19 in group B.", "Scores were 19 in group A and 12 in group B."),
                         ("قد يرتبط الالتزام بالدعم", "يرتبط الالتزام بالدعم")):
            self.assertTrue(s.compare(new, old)["check"], (old, new))

    def test_code_digits_are_not_facts(self):
        d = s.compare("Sleep helps.", "Sleep helps. :contentReference[oaicite:2]{index=2}")
        self.assertEqual([], d["lost"])

    def test_quoted_speech_and_arabic_blanks(self):
        self.assertEqual(set(), signs("هل ترغب في أن تشارك في الدراسة؟", "strong"))
        self.assertEqual(set(), signs("Would you like me to call your son?", "strong"))
        self.assertIn("unfilled blank", signs("[أدخل المرجع هنا]", "strong"))

    def test_docx_and_empty(self):
        path = os.path.join(tempfile.mkdtemp(), "a.docx")
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("word/document.xml", '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>I hope this </w:t></w:r><w:r><w:t>helps</w:t></w:r></w:p></w:body></w:document>')
        self.assertIn("chat reply", signs(s.read(path)))
        self.assertEqual([], s.scan("")["findings"])


if __name__ == "__main__":
    unittest.main()
