import unittest

import support

from playledger.formats import format_value, is_met
from playledger.render import render_report
from playledger.session import PlayledgerError

HEADER = "# Game Analytics: Session: 2025-01-02 15:12:33\n\n"


def render_run(block, fields):
    """:return: markdown of one block over one run, past the run heading"""
    document = support.build_document(run=[block], runs=[{"fields": fields}])
    text = render_report(document)
    prefix = HEADER + "## Run 1\n\n"
    assert text.startswith(prefix), text
    return text[len(prefix):]


class FormatTest(unittest.TestCase):
    def test_table_of_the_schema(self):
        for value, text, fixed, signed in (
            (466, "466", "466.0", "+466.0"),
            (12.0, "12", "12.0", "+12.0"),
            (3.5, "3.5", "3.5", "+3.5"),
            (-0.0, "0", "-0.0", "+0.0"),
        ):
            self.assertEqual(format_value(value), text)
            self.assertEqual(format_value(value, "fixed1"), fixed)
            self.assertEqual(format_value(value, "signed1"), signed)

    def test_signs_and_strings(self):
        self.assertEqual(format_value(-3.5, "signed1"), "-3.5")
        self.assertEqual(format_value(-0.04, "signed1"), "+0.0")
        self.assertEqual(format_value(-0.04), "0")
        self.assertEqual(format_value("100 * 4 = 400"), "100 * 4 = 400")

    def test_number_format_rejects_a_string(self):
        with self.assertRaises(PlayledgerError):
            format_value("12", "fixed1")

    def test_conditions(self):
        equals = {"field": "status", "equals": "Lost"}
        differs = {"field": "status", "notEquals": "Lost"}
        for fields, expected in (
            ({"status": "Lost"}, True),
            ({"status": "Won"}, False),
            ({}, False),
        ):
            self.assertEqual(is_met(equals, fields), expected)
            self.assertEqual(is_met(differs, fields), not expected)
        self.assertTrue(is_met(None, {}))


class DocumentTest(unittest.TestCase):
    def test_title_only(self):
        self.assertEqual(render_report(support.build_document()), HEADER)

    def test_subtitle(self):
        document = support.build_document()
        document["session"]["subtitle"] = "Game v1.0"
        self.assertEqual(render_report(document), HEADER + "Game v1.0\n\n")
        document["session"]["subtitle"] = ""
        self.assertEqual(render_report(document), HEADER)

    def test_runs_are_numbered(self):
        document = support.build_document(runs=[{}, {}])
        self.assertEqual(
            render_report(document), HEADER + "## Run 1\n\n## Run 2\n\n"
        )


class HeadingTest(unittest.TestCase):
    block = {
        "type": "heading",
        "level": 4,
        "text": "Run Duration",
        "field": "duration",
        "format": "fixed1",
        "suffix": " s",
    }

    def test_with_value(self):
        self.assertEqual(
            render_run(self.block, {"duration": 12.3}),
            "#### Run Duration: 12.3 s\n\n",
        )

    def test_skipped_without_its_field(self):
        self.assertEqual(render_run(self.block, {}), "")

    def test_text_alone(self):
        block = {"type": "heading", "level": 3, "text": "Notes"}
        self.assertEqual(render_run(block, {}), "### Notes\n\n")


class FactsTest(unittest.TestCase):
    block = {
        "type": "facts",
        "items": [
            {"label": "Mode", "field": "mode"},
            {
                "label": "Death Height",
                "field": "deathHeight",
                "format": "signed1",
                "when": {"field": "status", "equals": "Lost"},
            },
        ],
    }

    def test_all_items(self):
        fields = {"mode": "Full", "status": "Lost", "deathHeight": 12.0}
        self.assertEqual(
            render_run(self.block, fields),
            "- Mode: Full\n- Death Height: +12.0\n\n",
        )

    def test_false_condition_skips_item(self):
        fields = {"mode": "Full", "status": "Won", "deathHeight": 12.0}
        self.assertEqual(render_run(self.block, fields), "- Mode: Full\n\n")

    def test_no_item_skips_block(self):
        self.assertEqual(render_run(self.block, {}), "")


if __name__ == "__main__":
    unittest.main()
