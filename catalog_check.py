"""Scan a catalog CSV for the metadata problems that block migrations.

Detects duplicated UPCs (two products sharing one barcode), duplicated
ISRCs, missing identifiers and invalid codes. Run it before uploading a
catalog to a distributor.

Usage: python3 catalog_check.py catalog.csv
Expected columns (case-insensitive): title, isrc, upc
"""

import csv
import sys
from collections import Counter

from isrc import is_valid_isrc, normalize_isrc
from upc import is_valid_ean13, is_valid_upc


def check(path: str) -> list:
    problems = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    def col(row, name):
        for key in row:
            if key and key.strip().lower() == name:
                return (row[key] or "").strip()
        return ""
    upcs = Counter(col(r, "upc") for r in rows if col(r, "upc"))
    isrcs = Counter()
    for r in rows:
        code = col(r, "isrc")
        if code and is_valid_isrc(code):
            isrcs[normalize_isrc(code)] += 1
    for i, r in enumerate(rows, start=2):
        title = col(r, "title") or f"row {i}"
        upc, isrc = col(r, "upc"), col(r, "isrc")
        if not upc:
            problems.append(f"{title}: missing UPC")
        elif not (is_valid_upc(upc) or is_valid_ean13(upc)):
            problems.append(f"{title}: invalid UPC {upc}")
        elif upcs[upc] > 1:
            problems.append(f"{title}: duplicated UPC {upc} ({upcs[upc]} products)")
        if not isrc:
            problems.append(f"{title}: missing ISRC")
        elif not is_valid_isrc(isrc):
            problems.append(f"{title}: invalid ISRC {isrc}")
        elif isrcs[normalize_isrc(isrc)] > 1:
            problems.append(f"{title}: duplicated ISRC {isrc}")
    return problems


if __name__ == "__main__":
    issues = check(sys.argv[1])
    print("\n".join(issues) if issues else "Catalog OK: no problems found.")
    sys.exit(1 if issues else 0)
