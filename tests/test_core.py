import tempfile
import unittest
from pathlib import Path

from mdtoc.core import TocError, collect_headings, refresh_file, refresh_text, render_toc

SAMPLE = '''# Demo

<!-- toc -->
<!-- /toc -->

## Install

Text.

### Options

More.

## Install

Again.
'''


class HeadingTests(unittest.TestCase):
    def test_collects_selected_levels(self):
        headings = collect_headings(SAMPLE)
        self.assertEqual([h.title for h in headings], ['Install', 'Options', 'Install'])

    def test_duplicate_titles_get_suffixes(self):
        headings = collect_headings(SAMPLE)
        self.assertEqual([h.anchor for h in headings], ['install', 'options', 'install-1'])

    def test_fenced_code_is_ignored(self):
        text = '''# Demo

```md
## Not a heading
```

## Real
'''
        headings = collect_headings(text)
        self.assertEqual([h.title for h in headings], ['Real'])

    def test_tilde_fence_is_ignored(self):
        text = '''# Demo

~~~md
## Hidden
~~~

## Visible
'''
        headings = collect_headings(text)
        self.assertEqual([h.title for h in headings], ['Visible'])


class RenderTests(unittest.TestCase):
    def test_nested_items_are_indented(self):
        headings = collect_headings(SAMPLE)
        rendered = render_toc(headings)
        self.assertIn('  - [Options](#options)', rendered)
        self.assertIn('- [Install](#install-1)', rendered)


class RefreshTextTests(unittest.TestCase):
    def test_inserts_table_between_markers(self):
        updated, headings = refresh_text(SAMPLE)
        self.assertEqual(len(headings), 3)
        self.assertIn('- [Install](#install)', updated)
        self.assertIn('  - [Options](#options)', updated)
        self.assertTrue(updated.startswith('# Demo'))

    def test_missing_marker_raises(self):
        with self.assertRaises(TocError):
            refresh_text('''# Demo

## Missing
''')

    def test_missing_end_marker_raises(self):
        with self.assertRaises(TocError):
            refresh_text('''# Demo

<!-- toc -->

## One
''')


class RefreshFileTests(unittest.TestCase):
    def test_check_mode_does_not_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'notes.md'
            path.write_text(SAMPLE, encoding='utf-8')
            result = refresh_file(path, check=True)
            self.assertTrue(result.changed)
            self.assertEqual(path.read_text(encoding='utf-8'), SAMPLE)

    def test_backup_is_created_before_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'notes.md'
            path.write_text(SAMPLE, encoding='utf-8')
            result = refresh_file(path, backup=True)
            self.assertTrue(result.changed)
            self.assertEqual(result.backup_path, Path(tmp) / 'notes.md.bak')
            self.assertTrue(result.backup_path.exists())
