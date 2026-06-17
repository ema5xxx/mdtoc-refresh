'''Core logic for refreshing Markdown tables of contents.'''
from __future__ import annotations

import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, List, Optional

START_MARKER = '<!-- toc -->'
END_MARKER = '<!-- /toc -->'
FENCE_RE = re.compile(r'^(```|~~~)')
HEADING_RE = re.compile(r'^(#{1,6}) +(.*?)$')
NL = chr(10)


class TocError(Exception):
    '''Raised when a file cannot be refreshed safely.'''


@dataclass(frozen=True)
class Heading:
    level: int
    title: str
    anchor: str


@dataclass
class TocResult:
    path: Path
    changed: bool
    check: bool
    headings: List[Heading] = field(default_factory=list)
    backup_path: Optional[Path] = None


def slugify(title: str) -> str:
    text = title.strip().lower()
    chars = []
    for char in text:
        if char.isalnum() or char in ' -':
            chars.append(char)
        elif char.isspace():
            chars.append(' ')
    cleaned = ''.join(chars)
    slug = '-'.join(cleaned.split())
    return slug or 'section'


def collect_headings(text: str, min_level: int = 2, max_level: int = 3) -> List[Heading]:
    headings: List[Heading] = []
    seen = {}
    in_fence = False
    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = HEADING_RE.match(line)
        if not match:
            continue
        level = len(match.group(1))
        if level < min_level or level > max_level:
            continue
        title = match.group(2).strip().rstrip('#').strip()
        if not title:
            continue
        base = slugify(title)
        count = seen.get(base, 0)
        seen[base] = count + 1
        anchor = base if count == 0 else f'{base}-{count}'
        headings.append(Heading(level=level, title=title, anchor=anchor))
    return headings


def render_toc(headings: Iterable[Heading], min_level: int = 2) -> str:
    lines = []
    for heading in headings:
        indent = '  ' * max(0, heading.level - min_level)
        lines.append(f'{indent}- [{heading.title}](#{heading.anchor})')
    return NL.join(lines)


def replace_toc(text: str, toc_body: str) -> str:
    start = text.find(START_MARKER)
    if start == -1:
        raise TocError(f'missing start marker: {START_MARKER}')
    end = text.find(END_MARKER, start + len(START_MARKER))
    if end == -1:
        raise TocError(f'missing end marker: {END_MARKER}')
    before = text[: start + len(START_MARKER)]
    after = text[end:]
    body = toc_body.strip()
    if body:
        return f'{before}{NL}{NL}{body}{NL}{NL}{after}'
    return f'{before}{NL}{NL}{after}'


def refresh_text(text: str, min_level: int = 2, max_level: int = 3):
    headings = collect_headings(text, min_level=min_level, max_level=max_level)
    updated = replace_toc(text, render_toc(headings, min_level=min_level))
    return updated, headings


def refresh_file(path: Path, check: bool = False, backup: bool = False,
                 min_level: int = 2, max_level: int = 3) -> TocResult:
    if not path.exists():
        raise TocError(f'file not found: {path}')
    original = path.read_text(encoding='utf-8')
    updated, headings = refresh_text(original, min_level=min_level, max_level=max_level)
    changed = updated != original
    backup_path = None
    if changed and not check:
        if backup:
            backup_path = path.with_name(path.name + '.bak')
            shutil.copy2(path, backup_path)
        path.write_text(updated, encoding='utf-8')
    return TocResult(path=path, changed=changed, check=check, headings=headings,
                     backup_path=backup_path)
