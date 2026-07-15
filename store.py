'''SQLite history for dateinfo reports.'''

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable, Mapping


SCHEMA = '''
CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    iso_date TEXT NOT NULL,
    weekday TEXT NOT NULL,
    iso_year INTEGER NOT NULL,
    iso_week INTEGER NOT NULL,
    iso_weekday INTEGER NOT NULL,
    ordinal INTEGER NOT NULL,
    is_weekend INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS reports_date_idx ON reports(iso_date);
'''


def connect(path: Path) -> sqlite3.Connection:
    '''Open a database and ensure the schema exists.'''
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def save_records(path: Path, records: Iterable[Mapping[str, object]]) -> int:
    '''Insert records and return the number written.'''
    rows = []
    for record in records:
        rows.append((
            record['date'],
            record['weekday'],
            int(record['iso_year']),
            int(record['iso_week']),
            int(record['iso_weekday']),
            int(record['ordinal']),
            int(bool(record['is_weekend'])),
        ))
    if not rows:
        return 0
    with connect(path) as conn:
        conn.executemany(
            'INSERT INTO reports (iso_date, weekday, iso_year, iso_week, iso_weekday, ordinal, is_weekend) VALUES (?, ?, ?, ?, ?, ?, ?)',
            rows,
        )
        conn.commit()
    return len(rows)


def recent_records(path: Path, limit: int = 10) -> list[dict[str, object]]:
    '''Return the newest records, capped by limit.'''
    if limit < 1:
        raise ValueError('limit must be positive')
    with connect(path) as conn:
        cursor = conn.execute(
            'SELECT iso_date, weekday, iso_year, iso_week, ordinal, is_weekend FROM reports ORDER BY id DESC LIMIT ?',
            (limit,),
        )
        return [dict(row) for row in cursor.fetchall()]


def count_records(path: Path) -> int:
    '''Count rows in the reports table.'''
    with connect(path) as conn:
        row = conn.execute('SELECT COUNT(*) AS total FROM reports').fetchone()
        return int(row['total'])
