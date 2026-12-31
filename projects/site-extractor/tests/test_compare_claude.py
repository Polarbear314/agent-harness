"""Tests for src/compare_claude.py. Nothing is sent to Claude.

Run from projects/site-extractor/: python3 -m unittest tests.test_compare_claude
"""
import json
import os
import subprocess
import unittest
from unittest import mock

from src.compare_claude import MODEL, ask_claude
from src.extract import REPO


class AskClaude(unittest.TestCase):
    def ask(self, reply, returncode=0):
        def fake(command, **options):
            self.command, self.options = command, options
            self.files = os.listdir(options["cwd"])
            return subprocess.CompletedProcess(command, returncode, json.dumps(reply), "")
        with mock.patch("src.compare_claude.subprocess.run", fake):
            return ask_claude("the rules", "the text")

    def test_runs_in_an_empty_folder_outside_the_repo_with_no_tools(self):
        reply = {"structured_output": {"sites": []}, "modelUsage": {MODEL: {}}}
        self.assertEqual(json.loads(self.ask(reply)), {"sites": []})
        self.assertEqual(self.files, [])
        self.assertFalse(self.options["cwd"].startswith(str(REPO)))
        self.assertEqual(self.command[self.command.index("--tools") + 1], "")
        self.assertIn("--safe-mode", self.command)
        self.assertEqual(self.command[self.command.index("--system-prompt") + 1], "the rules")

    def test_errors_and_other_models_are_refused(self):
        with self.assertRaises(ValueError):
            self.ask({"is_error": True, "result": "limit"}, 1)
        with self.assertRaises(ValueError):
            self.ask({"structured_output": {}, "modelUsage": {"another-model": {}}})


if __name__ == "__main__":
    unittest.main()
