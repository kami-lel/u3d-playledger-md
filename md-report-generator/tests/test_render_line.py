import unittest

import support

from playledger.render import render_report
from playledger.session import PlayledgerError

BLOCK = {
    "type": "line",
    "title": "Height vs Time",
    "series": "samples",
    "x": "t",
    "y": "height",
    "xLabel": "Elapsed (s)",
    "yLabel": "Height (u)",
}
ROWS = [[0.0, 0.0], [0.5, 12.3]]


def render_run(block, rows=ROWS, fields=None):
    run = {
        "fields": fields or {},
        "series": {"samples": {"columns": ["t", "height"], "rows": rows}},
    }
    text = render_report(support.build_document(run=[block], runs=[run]))
    return text.split("## Run 1\n\n")[1]


def build_chart(y_axis):
    return (
        "```mermaid\n"
        "xychart-beta\n"
        '    title "Height vs Time"\n'
        '    x-axis "Elapsed (s)" [0.0, 0.5]\n'
        "    {}\n"
        "    line [0.0, 12.3]\n"
        "```\n\n"
    ).format(y_axis)


class LineTest(unittest.TestCase):
    def test_without_range(self):
        self.assertEqual(
            render_run(BLOCK), build_chart('y-axis "Height (u)"')
        )

    def test_range_of_numbers_and_fields(self):
        block = dict(BLOCK, min=0, max="heightMax")
        self.assertEqual(
            render_run(block, fields={"heightMax": 13.0}),
            build_chart('y-axis "Height (u)" 0 --> 13'),
        )

    def test_columns_are_picked_by_name(self):
        run = {
            "series": {
                "samples": {
                    "columns": ["height", "stamina", "t"],
                    "rows": [[0, 9, 0], [12.3, 9, 0.5]],
                }
            }
        }
        text = render_report(
            support.build_document(run=[BLOCK], runs=[run])
        )
        self.assertIn(build_chart('y-axis "Height (u)"'), text)

    def test_skipped_under_2_samples(self):
        self.assertEqual(render_run(BLOCK, rows=[]), "")
        self.assertEqual(render_run(BLOCK, rows=ROWS[:1]), "")

    def test_skipped_without_series(self):
        # neither its range field nor columns are then needed
        block = dict(BLOCK, series="absent", min=0, max="heightMax")
        self.assertEqual(render_run(block), "")

    def test_rejects_unknown_column(self):
        with self.assertRaisesRegex(PlayledgerError, "speed"):
            render_run(dict(BLOCK, y="speed"))

    def test_rejects_unusable_range_field(self):
        block = dict(BLOCK, min=0, max="heightMax")
        for fields in ({}, {"heightMax": "tall"}):
            with self.assertRaisesRegex(PlayledgerError, "heightMax"):
                render_run(block, fields=fields)


if __name__ == "__main__":
    unittest.main()
