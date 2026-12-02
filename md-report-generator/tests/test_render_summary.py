import unittest

import support

from playledger.render import render_report
from playledger.session import PlayledgerError

HEADER = "# Game Analytics: Session: 2025-01-02 15:12:33\n\n"
CAUSES = {
    "type": "countPie",
    "title": "Death Causes",
    "field": "cause",
    "order": ["Unknown", "Cobra", "Branch"],
}
BARS = {
    "type": "runBars",
    "title": "Final Score vs Run",
    "yLabel": "Score",
    "field": "score",
}
ONLY = {"field": "status", "equals": "Lost"}
SPLIT = {"field": "mode", "order": ["Full", "Hardcore"]}


def build_run(mode="Full", status="Lost", cause="Branch", score=1):
    return {
        "fields": {
            "mode": mode,
            "status": status,
            "cause": cause,
            "score": score,
        }
    }


def render_summary(runs, blocks, **report):
    """:return: markdown between the header and the first run"""
    document = support.build_document(runs=runs, summary=blocks, **report)
    text = render_report(document)
    assert text.startswith(HEADER), text
    return text[len(HEADER) : text.index("## Run 1\n")]


class SummaryTest(unittest.TestCase):
    def test_default_title_over_every_run(self):
        runs = [build_run(score=466), build_run(status="Won", score=12.5)]
        self.assertEqual(
            render_summary(runs, [BARS]),
            "## Session Summary\n"
            "\n"
            "#### Final Score vs Run\n"
            "\n"
            "```mermaid\n"
            "xychart-beta\n"
            '    title "Final Score vs Run"\n'
            '    x-axis "Run" ["1", "2"]\n'
            '    y-axis "Score"\n'
            "    bar [466, 12.5]\n"
            "```\n"
            "\n",
        )

    def test_filter_keeps_session_run_numbers(self):
        runs = [
            build_run(score=5),
            build_run(status="Won", score=6),
            build_run(score=7),
        ]
        text = render_summary(
            runs, [BARS], summaryOnly=ONLY, summaryTitle="Totals"
        )
        self.assertTrue(text.startswith("## Totals\n\n"))
        self.assertIn('x-axis "Run" ["1", "3"]', text)
        self.assertIn("bar [5, 7]", text)

    def test_skipped_with_no_counting_run(self):
        runs = [build_run(status="Won")]
        self.assertEqual(
            render_summary(runs, [BARS], summaryOnly=ONLY), ""
        )

    def test_heading_stands_without_any_block(self):
        self.assertEqual(
            render_summary([build_run()], []), "## Session Summary\n\n"
        )

    def test_no_run_at_all(self):
        document = support.build_document(summary=[BARS])
        self.assertEqual(render_report(document), HEADER)

    def test_count_pie_orders_values(self):
        runs = [
            build_run(cause="Web"),
            build_run(cause="Branch"),
            build_run(cause="Cobra"),
            build_run(cause="Branch"),
        ]
        self.assertEqual(
            render_summary(runs, [CAUSES]),
            "## Session Summary\n"
            "\n"
            "#### Death Causes\n"
            "\n"
            "```mermaid\n"
            "pie showData\n"
            "    title Death Causes\n"
            '    "Cobra" : 1\n'
            '    "Branch" : 2\n'
            '    "Web" : 1\n'
            "```\n"
            "\n",
        )

    def test_count_pie_skipped_with_nothing_counted(self):
        self.assertEqual(
            render_summary([{"fields": {}}], [CAUSES]),
            "## Session Summary\n\n",
        )

    def test_run_bars_reject_run_lacking_field(self):
        with self.assertRaisesRegex(PlayledgerError, "run 2.*score"):
            render_summary([build_run(), {"fields": {}}], [BARS])


class SplitTest(unittest.TestCase):
    def test_groups_follow_order_then_appearance(self):
        runs = [
            build_run(mode="Zen"),
            build_run(mode="Hardcore"),
            build_run(mode="Full"),
        ]
        text = render_summary(runs, [CAUSES, BARS], summarySplit=SPLIT)
        headings = [
            line for line in text.splitlines() if line.startswith("##")
        ]
        self.assertEqual(
            headings,
            [
                "## Session Summary",
                "### Full Runs",
                "#### Death Causes (Full)",
                "#### Final Score vs Run (Full)",
                "### Hardcore Runs",
                "#### Death Causes (Hardcore)",
                "#### Final Score vs Run (Hardcore)",
                "### Zen Runs",
                "#### Death Causes (Zen)",
                "#### Final Score vs Run (Zen)",
            ],
        )
        self.assertIn("    title Death Causes (Full)\n", text)
        self.assertIn('    title "Final Score vs Run (Full)"\n', text)
        self.assertIn('x-axis "Run" ["3"]', text)

    def test_single_value_does_not_split(self):
        runs = [build_run(), build_run(), build_run("Hardcore", "Won")]
        text = render_summary(
            runs, [BARS], summaryOnly=ONLY, summarySplit=SPLIT
        )
        self.assertNotIn("###  ", text)
        self.assertNotIn("Runs\n", text)
        self.assertNotIn("(Full)", text)

    def test_run_lacking_split_field_joins_no_group(self):
        runs = [
            build_run(),
            build_run("Hardcore"),
            {"fields": {"score": 99}},
        ]
        text = render_summary(runs, [BARS], summarySplit=SPLIT)
        self.assertNotIn("99", text)


if __name__ == "__main__":
    unittest.main()
