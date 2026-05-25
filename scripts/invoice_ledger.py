#!/usr/bin/env python3
"""Build an invoice intake ledger from local files."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import tempfile
from pathlib import Path


INVOICE_PATTERNS = {
    "invoice_number": re.compile(r"(?:invoice|inv|发票|票号)[^\dA-Z]{0,8}([A-Z0-9]{6,24})", re.I),
    "amount": re.compile(r"(?:amount|total|价税合计|金额)[^\d]{0,8}([0-9]+(?:\.[0-9]{1,2})?)", re.I),
    "date": re.compile(r"(20\d{2}[-年./]\d{1,2}[-月./]\d{1,2})"),
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract_text(path: Path) -> str:
    if path.suffix.lower() in {".txt", ".csv", ".json", ".md"}:
        return path.read_text(encoding="utf-8", errors="ignore")
    return path.name + "\n" + path.read_bytes()[:200000].decode("latin-1", errors="ignore")


def parse_invoice(path: Path) -> dict:
    text = extract_text(path)
    fields = {}
    for key, pattern in INVOICE_PATTERNS.items():
        match = pattern.search(text)
        fields[key] = match.group(1) if match else None
    return {
        "file": str(path),
        "name": path.name,
        "sha256": sha256(path),
        "size_bytes": path.stat().st_size,
        **fields,
        "needs_review": not fields.get("invoice_number") or not fields.get("amount"),
    }


def build_ledger(root: Path, csv_out: Path | None = None) -> dict:
    files = [p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in {".pdf", ".ofd", ".jpg", ".jpeg", ".png", ".txt"}]
    rows = [parse_invoice(path) for path in files]
    seen = {}
    duplicates = []
    for row in rows:
        key = row.get("invoice_number") or row["sha256"]
        if key in seen:
            duplicates.append({"key": key, "files": [seen[key], row["file"]]})
        else:
            seen[key] = row["file"]
    if csv_out:
        csv_out.parent.mkdir(parents=True, exist_ok=True)
        with csv_out.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) if rows else ["file"])
            writer.writeheader()
            writer.writerows(rows)
    return {
        "brand": "NexaForgeLab",
        "homepage": "https://www.deeplab.im/",
        "root": str(root),
        "invoice_count": len(rows),
        "rows": rows,
        "duplicates": duplicates,
        "csv_out": str(csv_out) if csv_out else None,
        "commercial_checks": [
            "do not log complete tax IDs or personal IDs",
            "manually review rows with needs_review=true",
            "dedupe by invoice number, amount, date, and file hash",
            "keep original invoice files with ledger links",
        ],
    }


def self_test() -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "invoice_INV123456_amount_88.50_2026-01-02.txt"
        path.write_text("invoice INV123456 amount 88.50 date 2026-01-02", encoding="utf-8")
        report = build_ledger(Path(tmp))
        return {"passed": report["invoice_count"] == 1 and report["rows"][0]["invoice_number"] == "INV123456", "report": report}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", nargs="?")
    parser.add_argument("--csv-out", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    data = self_test() if args.self_test else build_ledger(Path(args.root).expanduser(), args.csv_out)
    payload = json.dumps(data, ensure_ascii=False, indent=2)
    if args.out:
        args.out.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    return 0 if data.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())

