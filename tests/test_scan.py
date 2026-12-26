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
        self.assertIn("negative parallelism", signs("لا يقتصر على المريض"))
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
        self.assertEqual({"lost": [], "added": []}, s.compare("40% of 312 students used it (Ali, 2024). 10.1000/abc.1", old))
        d = s.compare("In 321 students, 40% used it.", old)
        self.assertIn("number 312", d["lost"])
        self.assertIn("number 321", d["added"])
        self.assertIn("citation (Ali, 2024)", d["lost"])
        self.assertIn("DOI 10.1000/abc.1", d["lost"])

    def test_docx_and_empty(self):
        path = os.path.join(tempfile.mkdtemp(), "a.docx")
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("word/document.xml", '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>I hope this </w:t></w:r><w:r><w:t>helps</w:t></w:r></w:p></w:body></w:document>')
        self.assertIn("chat reply", signs(s.read(path)))
        self.assertEqual([], s.scan("")["findings"])


if __name__ == "__main__":
    unittest.main()
