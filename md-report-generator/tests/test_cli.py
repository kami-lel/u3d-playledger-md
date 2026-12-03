import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest

import support

from playledger.cli import main

REPORT = b"# Game Analytics: Session: 2025-01-02 15:12:33\n\n"


class CliTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name

    def place(self, name, text=None):
        """:return: path of a file in the folder holding a valid session"""
        path = os.path.join(self.folder, name)
        if text is None:
            text = json.dumps(support.build_document())
        with open(path, "w", encoding="utf-8") as file:
            file.write(text)
        return path

    def run_cli(self, *arguments):
        """:return: exit code, standard output, standard error"""
        out = io.StringIO()
        err = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(list(arguments))
        return code, out.getvalue(), err.getvalue()

    def read(self, *parts):
        with open(os.path.join(self.folder, *parts), "rb") as file:
            return file.read()

    def test_file_renders_beside_itself(self):
        code, out, err = self.run_cli(self.place("a.json"))
        self.assertEqual((code, err), (0, ""))
        self.assertIn("a.md", out)
        # exact bytes: no byte order mark, no carriage return
        self.assertEqual(self.read("a.md"), REPORT)

    def test_folder_renders_each_json(self):
        self.place("a.json")
        self.place("b.JSON")
        self.place("notes.txt", "not a session")
        code, _, err = self.run_cli(self.folder)
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(
            sorted(os.listdir(self.folder)),
            ["a.json", "a.md", "b.JSON", "b.md", "notes.txt"],
        )

    def test_output_folder_is_created(self):
        target = os.path.join(self.folder, "out", "reports")
        code, _, _ = self.run_cli(self.place("a.json"), "-o", target)
        self.assertEqual(code, 0)
        self.assertEqual(self.read("out", "reports", "a.md"), REPORT)
        self.assertFalse(os.path.exists(os.path.join(self.folder, "a.md")))

    def test_bad_file_does_not_stop_the_rest(self):
        bad = self.place("a.json", "nope")
        self.place("b.json")
        code, _, err = self.run_cli(self.folder)
        self.assertEqual(code, 1)
        self.assertIn(bad, err)
        self.assertIn("not valid JSON", err)
        self.assertEqual(self.read("b.md"), REPORT)
        self.assertFalse(os.path.exists(os.path.join(self.folder, "a.md")))

    def test_render_error_names_the_file(self):
        document = support.build_document(
            runs=[{}],
            summary=[
                {
                    "type": "runBars",
                    "title": "T",
                    "yLabel": "Y",
                    "field": "score",
                }
            ],
        )
        path = self.place("a.json", json.dumps(document))
        code, _, err = self.run_cli(path)
        self.assertEqual(code, 1)
        self.assertIn(path, err)
        self.assertIn("score", err)

    def test_never_overwrites_its_input(self):
        path = self.place("a.md")
        before = self.read("a.md")
        code, _, err = self.run_cli(path)
        self.assertEqual(code, 1)
        self.assertIn("overwrite", err)
        self.assertEqual(self.read("a.md"), before)

    def test_reports_missing_input_and_empty_folder(self):
        for target, expected in (
            (os.path.join(self.folder, "absent.json"), "cannot read"),
            (self.folder, "no .json file"),
        ):
            code, _, err = self.run_cli(target)
            self.assertEqual(code, 1)
            self.assertIn(expected, err)

    def test_reports_unusable_output_folder(self):
        taken = self.place("taken", "a file")
        code, _, err = self.run_cli(self.place("a.json"), "-o", taken)
        self.assertEqual(code, 1)
        self.assertIn("cannot write", err)

    def test_runs_as_a_module(self):
        environment = dict(os.environ, PYTHONPATH=support.SOURCE_DIR)
        result = subprocess.run(
            [sys.executable, "-m", "playledger", self.place("a.json")],
            env=environment,
            capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.read("a.md"), REPORT)


class SampleTest(unittest.TestCase):
    def test_committed_report_matches_the_sample(self):
        base = os.path.join(support.EXAMPLES_DIR, support.SAMPLE_NAME)
        with tempfile.TemporaryDirectory() as folder:
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main([base + ".json", "-o", folder]), 0)
            path = os.path.join(folder, support.SAMPLE_NAME + ".md")
            # text mode: a checkout may turn line endings into CRLF
            with open(path, encoding="utf-8") as file:
                rendered = file.read()

        with open(base + ".md", encoding="utf-8") as file:
            self.assertEqual(rendered, file.read())


if __name__ == "__main__":
    unittest.main()
