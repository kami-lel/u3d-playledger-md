import json
import os
import tempfile
import unittest

import support

from playledger.session import PlayledgerError, load_session, parse_session


class ParseSessionTest(unittest.TestCase):
    def check_rejected(self, document, expected):
        text = document if isinstance(document, str) else json.dumps(document)
        with self.assertRaises(PlayledgerError) as caught:
            parse_session(text)
        self.assertIn(expected, str(caught.exception))

    def test_accepts_smallest_document(self):
        document = support.build_document()
        self.assertEqual(parse_session(json.dumps(document)), document)

    def test_accepts_sample(self):
        path = os.path.join(
            support.EXAMPLES_DIR, support.SAMPLE_NAME + ".json"
        )
        self.assertEqual(load_session(path)["playledger"], 1)

    def test_rejects_bad_json(self):
        self.check_rejected("{", "not valid JSON")
        self.check_rejected('{"playledger": NaN}', "not valid JSON")
        self.check_rejected("[]", "top level")

    def test_rejects_bad_version(self):
        document = support.build_document()
        for version, expected in (
            (2, "newer"),
            (0, "unknown format version"),
            (1.0, "integer"),
            (True, "integer"),
            ("1", "integer"),
        ):
            document["playledger"] = version
            self.check_rejected(document, expected)

        del document["playledger"]
        self.check_rejected(document, "playledger is missing")

    def test_newer_version_wins_over_structure(self):
        self.check_rejected({"playledger": 2}, "newer")

    def test_rejects_missing_required_keys(self):
        for owner, key in (
            ("report", "title"),
            ("report", "run"),
            ("session", "title"),
            ("session", "runs"),
        ):
            document = support.build_document()
            del document[owner][key]
            self.check_rejected(
                document, "{}.{} is missing".format(owner, key)
            )

    def test_rejects_unknown_block_type(self):
        self.check_rejected(
            support.build_document(run=[{"type": "radar"}]),
            'unknown block type "radar"',
        )
        # a summary block is unknown among run blocks
        self.check_rejected(
            support.build_document(run=[{"type": "countPie"}]),
            "unknown block type",
        )

    def test_rejects_broken_blocks(self):
        for block, expected in (
            ({"type": "heading", "level": 4}, "text is missing"),
            ({"type": "heading", "level": 0, "text": "A"}, "level"),
            (
                {"type": "facts", "items": [{"label": "A"}]},
                "items[0].field is missing",
            ),
            (
                {
                    "type": "facts",
                    "items": [{"label": "A", "field": "a", "format": "hex"}],
                },
                "format",
            ),
            ({"type": "events", "event": "coin"}, "title is missing"),
        ):
            self.check_rejected(
                support.build_document(run=[block]), expected
            )

    def test_rejects_half_a_range(self):
        block = {
            "type": "line",
            "title": "T",
            "series": "s",
            "x": "t",
            "y": "h",
            "xLabel": "X",
            "yLabel": "Y",
            "min": 0,
        }
        self.check_rejected(
            support.build_document(run=[block]), "both min and max"
        )

    def test_rejects_broken_data(self):
        for run, expected in (
            ({"fields": {"won": True}}, "string or number"),
            (
                {"series": {"s": {"columns": ["t", "h"], "rows": [[1.0]]}}},
                "numbers",
            ),
            ({"events": {"coin": [[]]}}, "numbers"),
            ({"events": {"coin": 3}}, "must be an array"),
        ):
            self.check_rejected(support.build_document(runs=[run]), expected)


class LoadSessionTest(unittest.TestCase):
    def test_error_names_the_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "broken.json")
            with open(path, "w", encoding="utf-8") as file:
                file.write("nope")

            for target in (path, os.path.join(folder, "absent.json")):
                with self.assertRaises(PlayledgerError) as caught:
                    load_session(target)
                self.assertIn(target, str(caught.exception))


if __name__ == "__main__":
    unittest.main()
