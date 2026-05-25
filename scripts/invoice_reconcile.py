#!/usr/bin/env python3
"""Reconcile invoice ledger rows against expected amounts or duplicate keys."""

from __future__ import annotations

import argparse
import csv
import json
import tempfile
from collections import defaultdict
from pathlib import Path


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def reconcile(ledger: Path, expected_total: float | None = None) -> dict:
    rows = read_csv(ledger)
    duplicates = defaultdict(list)
    total = 0.0
    review = []
    for row in rows:
        key = row.get("invoice_number") or row.get("sha256") or row.get("file")
        duplicates[key].append(row.get("file", ""))
        try:
            total += float(row.get("amount") or 0)
        except ValueError:
            review.append({"file": row.get("file"), "reason": "bad amount"})
        if str(row.get("needs_review", "")).lower() in {"true", "1", "yes"}:
            review.append({"file": row.get("file"), "reason": "needs_review"})
    duplicate_rows = [{"key": key, "files": files} for key, files in duplicates.items() if len(files) > 1]
    delta = None if expected_total is None else round(total - expected_total, 2)
    return {
        "brand": "NexaForgeLab",
        "homepage": "https://www.deeplab.im/",
        "ledger": str(ledger),
        "row_count": len(rows),
        "amount_total": round(total, 2),
        "expected_total": expected_total,
        "delta": delta,
        "duplicates": duplicate_rows,
        "review": review,
        "passed": (delta in {None, 0}) and not duplicate_rows and not review,
    }


def self_test() -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "ledger.csv"
        path.write_text("file,invoice_number,amount,needs_review\nf1,A,10,false\nf2,B,5,false\n", encoding="utf-8")
        report = reconcile(path, 15)
        return {"passed": report["passed"], "report": report}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("ledger", nargs="?")
    parser.add_argument("--expected-total", type=float)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    data = self_test() if args.self_test else reconcile(Path(args.ledger), args.expected_total)
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0 if data.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())

