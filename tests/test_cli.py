import tempfile
import unittest
from pathlib import Path

from mdtoc.cli import main

SAMPLE = '''# Demo

<!-- toc -->
<!-- /toc -->

## Install
'''


class CliTests(unittest.TestCase):
    def test_check_reports_stale_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'README.md'
            path.write_text(SAMPLE, encoding='utf-8')
            self.assertEqual(main([str(path), '--check']), 1)

    def test_check_reports_current_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'README.md'
            path.write_text(SAMPLE, encoding='utf-8')
            self.assertEqual(main([str(path)]), 0)
            self.assertEqual(main([str(path), '--check']), 0)

    def test_missing_file_returns_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'missing.md'
            self.assertEqual(main([str(path), '--check']), 2)

    def test_bad_levels_exit_via_argparse(self):
        with self.assertRaises(SystemExit) as ctx:
            main(['README.md', '--min-level', '4', '--max-level', '2'])
        self.assertEqual(ctx.exception.code, 2)
