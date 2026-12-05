import json
import sqlite3
from datetime import datetime, timezone


SCHEMA = """
CREATE TABLE IF NOT EXISTS samples (
    host TEXT NOT NULL, observed TEXT NOT NULL, payload TEXT NOT NULL,
    PRIMARY KEY (host, observed)
) WITHOUT ROWID;
"""


def instant(value):
    if not isinstance(value, str):
        raise ValueError("recorded_at must be a timestamp")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timezone required")
    return parsed.astimezone(timezone.utc).isoformat(timespec="microseconds")


def fractions(metric, keys):
    if not isinstance(metric, dict) or not all(type(metric.get(k)) is int for k in keys):
        raise ValueError(f"expected integer byte counts for {keys}")
    total, *parts = (metric[k] for k in keys)
    if total <= 0 or any(not 0 <= n <= total for n in parts) or sum(parts) > total:
        raise ValueError("inconsistent capacity")


def normalize(record):
    if not isinstance(record, dict) or type(record.get("schema")) is not int or record["schema"] != 1:
        raise ValueError("expected Kaliki snapshot schema 1")
    if not all(isinstance(record.get(k), str) and record[k] for k in ("system", "architecture")):
        raise ValueError("missing platform identity")
    fractions(record.get("disk"), ("total_bytes", "used_bytes", "free_bytes"))
    if "memory" not in record:
        raise ValueError("missing memory field")
    if record["memory"] is not None:
        fractions(record["memory"], ("total_bytes", "available_bytes"))
    return {**record, "recorded_at": instant(record.get("recorded_at"))}


def connect(path):
    db = sqlite3.connect(path, timeout=10)
    db.executescript(SCHEMA)
    return db


def ingest(db, host, records):
    if not isinstance(host, str) or not host.strip():
        raise ValueError("host label required")
    inserted = duplicates = 0
    with db:
        for i, record in enumerate(records, 1):
            try:
                record = normalize(record)
                at = record["recorded_at"]
                text = json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False)
                cursor = db.execute("INSERT INTO samples VALUES(?,?,?) ON CONFLICT DO NOTHING", (host, at, text))
                if cursor.rowcount == 1:
                    inserted += 1
                else:
                    existing, = db.execute("SELECT payload FROM samples WHERE host=? AND observed=?", (host, at)).fetchone()
                    if existing != text:
                        raise ValueError("conflicting snapshot for same host and instant")
                    duplicates += 1
            except ValueError as exc:
                raise ValueError(f"snapshot {i}: {exc}") from exc
    return {"inserted": inserted, "duplicates": duplicates}


def history(db, host, since=None, until=None):
    clauses, params = ["host=?"], [host]
    if since is not None:
        clauses.append("observed>=?")
        params.append(instant(since))
    if until is not None:
        clauses.append("observed<?")
        params.append(instant(until))
    if since and until and params[-2] >= params[-1]:
        raise ValueError("since must precede until")
    sql = "SELECT payload FROM samples WHERE " + " AND ".join(clauses) + " ORDER BY observed"
    for (payload,) in db.execute(sql, params):
        yield json.loads(payload)
