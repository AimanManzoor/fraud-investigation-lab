"""Replay end-of-day review queues against a read-only synthetic snapshot."""
from contextlib import closing, nullcontext
from pathlib import Path
import sqlite3

from src.demo import demo_database
from src.explorer import TYPES
from src.money import to_minor_units


def replay(source, source_kind, threshold, capacity):
    if source_kind not in ("demo", "full"):
        raise ValueError("Unknown source")
    if type(capacity) is not int or capacity < 0:
        raise ValueError("Daily capacity must be a nonnegative integer")
    minimum = to_minor_units(threshold)
    context = demo_database(source) if source_kind == "demo" else nullcontext(source)
    with context as path, closing(sqlite3.connect(
        Path(path).resolve().as_uri() + "?mode=ro", uri=True
    )) as db:
        db.execute("BEGIN")
        total, labels, invalid = db.execute(f"""
            SELECT COUNT(*), SUM(is_fraud), SUM(CASE WHEN
                typeof(step) != 'integer' OR step < 1 OR
                typeof(record_id) != 'integer' OR record_id < 1 OR
                typeof(amount_minor) != 'integer' OR amount_minor < 0 OR
                typeof(transaction_type) != 'text' OR
                transaction_type NOT IN ({','.join('?' for _ in TYPES)}) OR
                typeof(is_fraud) != 'integer' OR is_fraud NOT IN (0,1) OR
                typeof(legacy_flag) != 'integer' OR legacy_flag NOT IN (0,1)
                THEN 1 ELSE 0 END)
            FROM transactions
        """, TYPES).fetchone()
        if not total or invalid:
            raise ValueError("Missing or invalid transaction data")

        # Only alert candidates are sorted. Labels never influence the order.
        rows = db.execute("""
            SELECT (step - 1) / 24 AS day_index, legacy_flag,
                   (transaction_type='TRANSFER' AND amount_minor>=?) AS candidate,
                   is_fraud
            FROM transactions WHERE legacy_flag=1 OR
                (transaction_type='TRANSFER' AND amount_minor>=?)
            ORDER BY day_index, amount_minor DESC, step, record_id
        """, (minimum, minimum))
        policies = {key: dict(alerts=0, reviewed=0, hits=0, overflow_days=0)
                    for key in ("Legacy", "Replace", "Combine")}
        previous = None
        for day, legacy, candidate, label in rows:
            if day != previous:
                used = dict.fromkeys(policies, 0)
                previous = day
            for name, eligible in (("Legacy", legacy), ("Replace", candidate),
                                   ("Combine", legacy or candidate)):
                if not eligible:
                    continue
                counts = policies[name]
                counts["alerts"] += 1
                if used[name] < capacity:
                    counts["reviewed"] += 1
                    counts["hits"] += label
                elif used[name] == capacity:
                    counts["overflow_days"] += 1
                used[name] += 1
        return dict(records=total, labels=labels, policies=policies,
                    source=source_kind, threshold=threshold, capacity=capacity)
