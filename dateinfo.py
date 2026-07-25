'''Report weekday and ISO week information for dates in a range.'''

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Iterable, Sequence


def parse_date(value: str) -> date:
    '''Parse an ISO date or raise an argparse error.'''
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f'invalid ISO date: {value}') from exc


def parse_span(value: str) -> int:
    '''Parse the number of days to report.'''
    try:
        span = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f'invalid range: {value}') from exc
    if not 1 <= span <= 3660:
        raise argparse.ArgumentTypeError('range must be between 1 and 3660')
    return span


def iter_dates(start: date, span: int) -> Iterable[date]:
    '''Yield consecutive dates beginning at start.'''
    for offset in range(span):
        yield start + timedelta(days=offset)


def build_record(day: date) -> dict[str, object]:
    '''Build one report record for a date.'''
    iso = day.isocalendar()
    return {
        'date': day.isoformat(),
        'weekday': day.strftime('%A'),
        'iso_year': iso.year,
        'iso_week': iso.week,
        'iso_weekday': iso.weekday,
        'ordinal': day.timetuple().tm_yday,
        'is_weekend': day.weekday() >= 5,
    }


def format_text(record: dict[str, object]) -> str:
    '''Render one record as a compact text line.'''
    date_text = record['date']
    weekday = record['weekday']
    iso_year = record['iso_year']
    iso_week = int(record['iso_week'])
    ordinal = record['ordinal']
    return f'{date_text} {weekday:<9} ISO {iso_year}-W{iso_week:02d} day {ordinal:03d}'


def save_to_db(path: Path, records: list[dict[str, object]]) -> int:
    '''Persist records through the local store module.'''
    from store import save_records
    return save_records(path, records)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='dateinfo',
        description='Report weekday and ISO week information for a date range.',
    )
    parser.add_argument('start', type=parse_date, help='first date in ISO YYYY-MM-DD form')
    parser.add_argument('--range', dest='span', type=parse_span, default=1, metavar='DAYS', help='number of days to report')
    parser.add_argument('--json', action='store_true', help='print one JSON object per line')
    parser.add_argument('--db', type=Path, help='append reports to a SQLite database')
    parser.add_argument('--quiet', action='store_true', help='suppress the database confirmation')
    return parser


def run(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    records = [build_record(day) for day in iter_dates(args.start, args.span)]
    for record in records:
        if args.json:
            print(json.dumps(record, sort_keys=True))
        else:
            print(format_text(record))
    if args.db is not None:
        try:
            count = save_to_db(args.db, records)
        except (OSError, sqlite3.Error) as exc:
            print(f'dateinfo: cannot write database: {exc}', file=sys.stderr)
            return 1
        if not args.quiet:
            print(f'saved {count} records to {args.db}', file=sys.stderr)
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    return run(argv)


if __name__ == '__main__':
    raise SystemExit(main())
