#!/usr/bin/env python3
'''Pretty-print JSON files with optional key sorting and in-place backups.'''

from __future__ import annotations

import argparse
import json
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence

DEFAULT_INDENT = 2
MAX_INDENT = 8
DEFAULT_BACKUP_SUFFIX = '.bak'


@dataclass(frozen=True)
class FormatOptions:
    '''Formatting settings shared by the CLI and tests.'''

    indent: int = DEFAULT_INDENT
    sort_keys: bool = False
    in_place: bool = False
    backup_suffix: str = DEFAULT_BACKUP_SUFFIX

    def validate(self) -> None:
        if self.indent < 0 or self.indent > MAX_INDENT:
            raise ValueError(f'indent must be between 0 and {MAX_INDENT}')
        if not self.backup_suffix:
            raise ValueError('backup suffix must not be empty')


@dataclass(frozen=True)
class FileResult:
    '''Outcome of processing one input file.'''

    path: Path
    changed: bool
    backup: Path | None = None


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog='jsonfmt',
        description='Pretty-print JSON files and optionally sort object keys.',
    )
    parser.add_argument('paths', nargs='+', type=Path, help='JSON files to process')
    parser.add_argument('--sort', action='store_true', help='sort object keys')
    parser.add_argument(
        '--indent',
        type=int,
        default=DEFAULT_INDENT,
        help=f'spaces per level (0-{MAX_INDENT})',
    )
    parser.add_argument(
        '--backup-suffix',
        default=DEFAULT_BACKUP_SUFFIX,
        help='suffix for the backup copy',
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        '--in-place',
        action='store_true',
        help='rewrite the file and keep a backup',
    )
    mode.add_argument(
        '--check',
        action='store_true',
        help='report files that need formatting and exit 1',
    )
    return parser.parse_args(argv)


def render_json(value: Any, options: FormatOptions) -> str:
    return json.dumps(
        value,
        indent=options.indent,
        sort_keys=options.sort_keys,
        ensure_ascii=False,
    ) + '\n'


def backup_path_for(path: Path, suffix: str) -> Path:
    return path.with_name(path.name + suffix)


def process_file(path: Path, options: FormatOptions) -> FileResult:
    original = path.read_text(encoding='utf-8')
    value = json.loads(original)
    formatted = render_json(value, options)
    changed = formatted != original
    if not changed or not options.in_place:
        return FileResult(path=path, changed=changed)
    backup = backup_path_for(path, options.backup_suffix)
    shutil.copy2(path, backup)
    path.write_text(formatted, encoding='utf-8')
    return FileResult(path=path, changed=True, backup=backup)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    options = FormatOptions(
        indent=args.indent,
        sort_keys=args.sort,
        in_place=args.in_place,
        backup_suffix=args.backup_suffix,
    )
    try:
        options.validate()
    except ValueError as exc:
        print(f'jsonfmt: {exc}', file=sys.stderr)
        return 2

    exit_code = 0
    for path in args.paths:
        try:
            result = process_file(path, options)
        except FileNotFoundError:
            print(f'jsonfmt: not found: {path}', file=sys.stderr)
            exit_code = 1
            continue
        except json.JSONDecodeError as exc:
            print(f'jsonfmt: invalid json in {path}: {exc}', file=sys.stderr)
            exit_code = 1
            continue
        except OSError as exc:
            print(f'jsonfmt: {path}: {exc}', file=sys.stderr)
            exit_code = 1
            continue

        if args.check and result.changed:
            print(f'jsonfmt: needs formatting: {path}', file=sys.stderr)
            exit_code = 1
        elif result.changed:
            action = 'rewrote' if result.backup else 'formatted'
            print(f'{action} {path}')
        else:
            print(f'unchanged {path}')

    return exit_code


if __name__ == '__main__':
    raise SystemExit(main())
