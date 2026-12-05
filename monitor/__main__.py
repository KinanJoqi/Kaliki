import argparse
import json
import sqlite3
import sys
import time
import math
from contextlib import closing

from diagnostics import snapshot
from .counters import collect, interval
from .archive import connect, history, ingest
from .pressure import analyze
from .report import html_report


def read_lines(file):
    for line, raw in enumerate(file, 1):
        try:
            yield json.loads(raw)
        except ValueError as exc:
            raise ValueError(f"line {line}: {exc}") from exc


def main():
    parser = argparse.ArgumentParser(description="Kaliki local measurement archive")
    parser.add_argument("--db")
    parser.add_argument("--host", help="local device label")
    sub = parser.add_subparsers(dest="command", required=True)
    counters = sub.add_parser("counters", help="measure CPU and interface counter deltas")
    counters.add_argument("--interval", type=float, default=1.0, help="seconds between samples")
    sub.add_parser("record")
    sub.add_parser("import").add_argument("jsonl")
    export = sub.add_parser("export")
    report = sub.add_parser("report")
    for mode in (export, report):
        mode.add_argument("--since")
        mode.add_argument("--until")
    report.add_argument("--enter", type=float, default=15)
    report.add_argument("--recover", type=float, default=22)
    report.add_argument("--max-gap", type=int, default=900)
    report.add_argument("--format", choices=("json", "html"), default="json")
    args = parser.parse_args()
    try:
        if args.command == "counters":
            if not math.isfinite(args.interval) or args.interval <= 0:
                raise ValueError("interval must be positive and finite")
            before = collect()
            time.sleep(args.interval)
            print(json.dumps(interval(before, collect()), indent=2))
            return 0
        if not args.db or not args.host:
            parser.error("--db and --host are required for archive operations")
        with closing(connect(args.db)) as db:
            if args.command == "record":
                print(json.dumps(ingest(db, args.host, [snapshot()])))
            elif args.command == "import":
                with open(args.jsonl, encoding="utf-8") as file:
                    print(json.dumps(ingest(db, args.host, read_lines(file))))
            else:
                records = history(db, args.host, args.since, args.until)
                if args.command == "export":
                    for record in records:
                        print(json.dumps(record))
                else:
                    result = analyze(records, args.enter, args.recover, args.max_gap)
                    print(html_report(args.host, result) if args.format == "html" else json.dumps(result, indent=2))
    except (OSError, sqlite3.Error, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
