# dateinfo-cli

Tiny CLI that prints weekday, ISO week, and ordinal day for every date in a range. It uses the standard library only: `argparse`, `pathlib`, `sqlite3`, `json`.

```
python -m dateinfo 2024-02-29 --range 7
```

The range starts at the supplied date and includes the requested number of days. `--json` prints one object per line. `--db history.sqlite` appends each report to a local SQLite table and prints a short confirmation.

Dates use ISO `YYYY-MM-DD`. Invalid dates and out-of-range spans exit with code 2. Run tests with `python -m unittest discover -s tests`.
