# mdtoc-refresh

`mdtoc` keeps a Markdown table of contents in sync with the headings in a file.
It edits only the lines between `<!-- toc -->` and `<!-- /toc -->`, so the rest of the document stays untouched.

## Quick start

```sh
python -m mdtoc.cli README.md --check
python -m mdtoc.cli README.md
```

The first command reports whether the table is stale. The second rewrites it in place.

## Flags

| Flag | Default | What it does |
| --- | --- | --- |
| `path` | required | Markdown file to inspect or update. |
| `--check` | off | Exit with `1` when the table would change; never writes. |
| `--backup` | off | Copy the file to `NAME.bak` before writing. |
| `--min-level` | `2` | First heading level included in the table. |
| `--max-level` | `3` | Last heading level included in the table. |

Exit codes are simple: `0` means success or up to date, `1` means `--check` found work, and `2` means the file or markers could not be used.

## Sample input

```md
# Notes

<!-- toc -->
<!-- /toc -->

## Setup

### Install

## Setup
```

Run `python -m mdtoc.cli notes.md` and the marker block becomes:

```md
<!-- toc -->

- [Setup](#setup)
  - [Install](#install)
- [Setup](#setup-1)

<!-- /toc -->
```

The duplicate heading gets the `-1` suffix, matching common Markdown anchor rules.

## Marker rules

Both markers must be present and in order. Headings inside fenced code blocks are ignored, and the H1 title is skipped by default.

## Tests

```sh
python -m unittest discover -s tests
```
