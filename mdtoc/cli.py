'''Command line entry point for mdtoc.'''
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional, Sequence

from .core import TocError, refresh_file


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='mdtoc',
        description='Insert or refresh a Markdown table of contents between marker comments.',
    )
    parser.add_argument('path', type=Path, help='Markdown file to refresh')
    parser.add_argument('--check', action='store_true', help='report changes without writing')
    parser.add_argument('--backup', action='store_true', help='keep a .bak copy before writing')
    parser.add_argument('--min-level', type=int, default=2, help='first heading level to include (default: 2)')
    parser.add_argument('--max-level', type=int, default=3, help='last heading level to include (default: 3)')
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.min_level < 1 or args.max_level > 6 or args.min_level > args.max_level:
        parser.error('heading levels must satisfy 1 <= min <= max <= 6')
    try:
        result = refresh_file(
            args.path,
            check=args.check,
            backup=args.backup,
            min_level=args.min_level,
            max_level=args.max_level,
        )
    except TocError as exc:
        print(f'mdtoc: {exc}', file=sys.stderr)
        return 2
    except OSError as exc:
        print(f'mdtoc: cannot read or write {args.path}: {exc}', file=sys.stderr)
        return 2

    if args.check:
        if result.changed:
            print(f'out of date: {result.path}')
            return 1
        print(f'up to date: {result.path}')
        return 0

    if result.changed:
        print(f'updated: {result.path} ({len(result.headings)} headings)')
    else:
        print(f'unchanged: {result.path}')
    if result.backup_path:
        print(f'backup: {result.backup_path}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
