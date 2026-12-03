import unittest

import support

from playledger.render import render_report
from playledger.session import PlayledgerError

PIE = {
    "type": "pie",
    "title": "Score Split",
    "slices": [
        {"label": "Height", "field": "heightScore"},
        {"label": "Banana", "field": "bananaScore"},
    ],
}
EVENTS = {
    "type": "events",
    "event": "banana",
    "title": "Banana Count",
    "columns": ["y"],
}


def render_run(block, **run):
    text = render_report(support.build_document(run=[block], runs=[run]))
    return text.split("## Run 1\n\n")[1]


class PieTest(unittest.TestCase):
    def test_slices_in_listed_order(self):
        fields = {"bananaScore": 30.0, "heightScore": 400}
        self.assertEqual(
            render_run(PIE, fields=fields),
            "```mermaid\n"
            "pie showData\n"
            "    title Score Split\n"
            '    "Height" : 400\n'
            '    "Banana" : 30\n'
            "```\n\n",
        )

    def test_leaves_out_absent_and_empty_slices(self):
        text = render_run(PIE, fields={"heightScore": 400, "bananaScore": 0})
        self.assertIn('"Height"', text)
        self.assertNotIn('"Banana"', text)
        self.assertNotIn(
            '"Height"', render_run(PIE, fields={"bananaScore": 5})
        )

    def test_skipped_with_no_slice(self):
        self.assertEqual(render_run(PIE, fields={"heightScore": -1}), "")
        self.assertEqual(render_run(PIE), "")

    def test_rejects_string_slice(self):
        with self.assertRaisesRegex(PlayledgerError, "heightScore"):
            render_run(PIE, fields={"heightScore": "400"})


class EventsTest(unittest.TestCase):
    def test_table_with_column(self):
        rows = [[12.9, 40.1], [65.0, 57, 99]]
        self.assertEqual(
            render_run(EVENTS, events={"banana": rows}),
            "#### Banana Count: 2\n"
            "\n"
            "| # | Time | y |\n"
            "|---|---|---|\n"
            "| 1 | +00:00:12 | 40.1 |\n"
            "| 2 | +00:01:05 | 57.0 |\n"
            "\n",
        )

    def test_table_without_column(self):
        block = {"type": "events", "event": "pause", "title": "Pause"}
        self.assertEqual(
            render_run(block, events={"pause": [[3599.9, 1.0]]}),
            "#### Pause: 1\n"
            "\n"
            "| # | Time |\n"
            "|---|---|\n"
            "| 1 | +00:59:59 |\n"
            "\n",
        )

    def test_hours_wrap_at_a_day(self):
        text = render_run(EVENTS, events={"banana": [[90061.0, 1.0]]})
        self.assertIn("| 1 | +01:01:01 | 1.0 |", text)

    def test_no_row_prints_only_the_heading(self):
        for events in ({}, {"banana": []}):
            self.assertEqual(
                render_run(EVENTS, events=events),
                "#### Banana Count: 0\n\n",
            )

    def test_rejects_row_short_of_a_column(self):
        with self.assertRaisesRegex(PlayledgerError, "banana"):
            render_run(EVENTS, events={"banana": [[1.0]]})


if __name__ == "__main__":
    unittest.main()
