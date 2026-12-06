"""Automated tests for shared CSV validation."""

import tempfile
import unittest
from pathlib import Path

from csv_utils import load_validated_csv


class TestCSVUtils(unittest.TestCase):

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)

        self.path = Path(
            self.directory.name
        ) / "sample.csv"

        self.required_columns = (
            "product_id",
            "demand",
        )

    def write_csv(self, content, encoding="utf-8"):
        self.path.write_text(
            content,
            encoding=encoding, newline=""
        )

    def load_data(self):
        return load_validated_csv(
            self.path,
            self.required_columns
        )

    def test_valid_csv(self):
        self.write_csv(
            "product_id,demand\n"
            "P001,100\n"
            "P002,200\n"
        )

        records = self.load_data()

        self.assertEqual(len(records), 2)
        self.assertEqual(
            records[0]["product_id"], "P001"
        )
        self.assertEqual(
            records[0]["demand"], "100"
        )

    def test_utf8_bom(self):
        self.write_csv(
            "product_id,demand\nP001,100\n",
            encoding="utf-8-sig"
        )

        records = self.load_data()

        self.assertEqual(len(records), 1)

    def test_additional_named_columns(self):
        self.write_csv(
            "product_id,demand,description\n"
            "P001,100,Sample product\n"
        )

        records = self.load_data()

        self.assertEqual(
            records[0]["description"],
            "Sample product"
        )

    def test_reordered_columns(self):
        self.write_csv(
            "demand,product_id\n100,P001\n"
        )

        records = self.load_data()

        self.assertEqual(
            records[0]["product_id"], "P001"
        )

    def test_missing_required_column(self):
        self.write_csv(
            "product_id\nP001\n"
        )

        with self.assertRaisesRegex(
            ValueError, "missing required columns"
        ):
            self.load_data()

    def test_duplicate_headers(self):
        self.write_csv(
            "product_id,demand,demand\n"
            "P001,100,200\n"
        )

        with self.assertRaisesRegex(
            ValueError, "duplicate column headers"
        ):
            self.load_data()

    def test_empty_header(self):
        self.write_csv(
            "product_id,demand,\n"
            "P001,100,extra\n"
        )

        with self.assertRaisesRegex(
            ValueError, "empty column header"
        ):
            self.load_data()

    def test_whitespace_header(self):
        self.write_csv(
            "product_id,demand,   \n"
            "P001,100,extra\n"
        )

        with self.assertRaisesRegex(
            ValueError, "empty column header"
        ):
            self.load_data()

    def test_missing_field(self):
        self.write_csv(
            "product_id,demand\nP001\n"
        )

        with self.assertRaisesRegex(
            ValueError, "missing field"
        ):
            self.load_data()

    def test_extra_field(self):
        self.write_csv(
            "product_id,demand\n"
            "P001,100,unexpected\n"
        )

        with self.assertRaisesRegex(
            ValueError, "extra fields"
        ):
            self.load_data()

    def test_empty_required_value(self):
        self.write_csv(
            "product_id,demand\nP001,\n"
        )

        with self.assertRaisesRegex(
            ValueError, "empty required value"
        ):
            self.load_data()

    def test_whitespace_required_value(self):
        self.write_csv(
            "product_id,demand\nP001,   \n"
        )

        with self.assertRaisesRegex(
            ValueError, "empty required value"
        ):
            self.load_data()

    def test_empty_optional_value(self):
        self.write_csv(
            "product_id,demand,description\n"
            "P001,100,\n"
        )

        records = self.load_data()

        self.assertEqual(
            records[0]["description"], ""
        )

    def test_empty_file(self):
        self.write_csv("")

        with self.assertRaisesRegex(
            ValueError, "empty or missing a header"
        ):
            self.load_data()

    def test_header_only_file(self):
        self.write_csv(
            "product_id,demand\n"
        )

        with self.assertRaisesRegex(
            ValueError, "no data records"
        ):
            self.load_data()

    def test_malformed_csv(self):
        self.write_csv(
            'product_id,demand\n"P001,100\n'
        )

        with self.assertRaisesRegex(
            ValueError, "Malformed CSV"
        ):
            self.load_data()

    def test_quoted_field_with_comma(self):
        self.write_csv(
            "product_id,demand,description\n"
            'P001,100,"Product, large"\n'
        )

        records = self.load_data()

        self.assertEqual(
            records[0]["description"],
            "Product, large"
        )

    def test_quoted_multiline_field(self):
        self.write_csv(
            "product_id,demand,description\n"
            'P001,100,"Line one\nLine two"\n'
        )

        records = self.load_data()

        self.assertEqual(
            records[0]["description"],
            "Line one\nLine two"
        )

    def test_blank_lines_between_records(self):
        self.write_csv(
            "product_id,demand\n"
            "P001,100\n\n"
            "P002,200\n"
        )

        records = self.load_data()

        self.assertEqual(len(records), 2)

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            self.load_data()

    def test_empty_required_columns(self):
        self.write_csv(
            "product_id,demand\nP001,100\n"
        )

        with self.assertRaisesRegex(
            ValueError, "At least one required column"
        ):
            load_validated_csv(self.path, [])


if __name__ == "__main__":
    unittest.main()
