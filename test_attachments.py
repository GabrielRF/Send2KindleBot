import unittest
from email import policy
from email.parser import BytesParser
from pathlib import Path
from tempfile import TemporaryDirectory

from attachments import document_name, make_attachment


class AttachmentTests(unittest.TestCase):
    def test_document_name(self):
        self.assertEqual(document_name("books/Текст.epub"), "Текст.epub")
        self.assertEqual(document_name("books\\文\r\n档.pdf"), "文档.pdf")
        self.assertEqual(document_name(None), "")

    def test_filename_survives_mail_serialisation(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "file_42.epub"
            path.write_bytes(b"book data")
            for original, expected in [
                ("Книга.epub", "Книга.epub"),
                ("读物.mobi", "读物.epub"),
                ('A "quote".epub', 'A "quote".epub'),
                ("Café.vol.1.epub", "Café.vol.1.epub"),
                ("برنامه\u200cنویسی.epub", "برنامه\u200cنویسی.epub"),
                ("Book.epub", "Book.epub"),
                ("資料" * 60 + ".epub", "資料" * 60 + ".epub"),
            ]:
                with self.subTest(original=original):
                    attachment = make_attachment(path, original)
                    raw = attachment.as_bytes(policy=policy.SMTP)
                    self.assertLessEqual(max(map(len, raw.splitlines())), 998)
                    parsed = BytesParser(policy=policy.default).parsebytes(raw)
                    self.assertEqual(parsed.get_filename(), expected)
                    self.assertEqual(parsed.get_payload(decode=True), b"book data")
                    self.assertEqual(parsed.get_content_disposition(), "attachment")
