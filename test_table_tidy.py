import csv
from pathlib import Path
import tempfile
import unittest

from table_tidy import clean_csv, main


class CleanCsvTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.source = Path(self.directory.name) / "input.csv"
        self.output = Path(self.directory.name) / "output.csv"

    def write(self, content):
        self.source.write_text(content, encoding="utf-8")

    def test_trim_and_deduplicate(self):
        self.write('\ufeff name , city \n Alice , Paris \nAlice,Paris\nBob,Rome\n')
        result = clean_csv(self.source, self.output, deduplicate=True)
        self.assertEqual(result, {"input_rows": 3, "output_rows": 2, "removed_rows": 1})
        with self.output.open(encoding="utf-8", newline="") as handle:
            self.assertEqual(list(csv.reader(handle)),
                             [["name", "city"], ["Alice", "Paris"], ["Bob", "Rome"]])

    def test_quoted_fields(self):
        self.write('name,notes\nAlice,"hello, world"\n')
        clean_csv(self.source, self.output)
        with self.output.open(encoding="utf-8", newline="") as handle:
            self.assertEqual(list(csv.reader(handle))[1], ["Alice", "hello, world"])

    def test_invalid_row_leaves_no_output(self):
        self.write("a,b\n1,2\n3\n")
        with self.assertRaises(ValueError):
            clean_csv(self.source, self.output)
        self.assertFalse(self.output.exists())
        self.assertEqual(list(self.source.parent.glob("*.tmp")), [])

    def test_duplicate_headers_rejected(self):
        self.write("a, a\n1,2\n")
        with self.assertRaises(ValueError):
            clean_csv(self.source, self.output)

    def test_empty_file_rejected(self):
        self.write("")
        with self.assertRaises(ValueError):
            clean_csv(self.source, self.output)

    def test_existing_output_preserved(self):
        self.write("a\n1\n")
        self.output.write_text("original", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            clean_csv(self.source, self.output)
        self.assertEqual(self.output.read_text(encoding="utf-8"), "original")
        clean_csv(self.source, self.output, overwrite=True)
        self.assertNotEqual(self.output.read_text(encoding="utf-8"), "original")

    def test_source_cannot_be_overwritten(self):
        self.write("a\n1\n")
        with self.assertRaises(ValueError):
            clean_csv(self.source, self.source, overwrite=True)

    def test_cli_reports_failure(self):
        self.assertEqual(main([str(self.source), str(self.output)]), 1)


if __name__ == "__main__":
    unittest.main()
