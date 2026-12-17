"""Scan a catalog CSV for the metadata problems that block migrations.

Context matters, so findings carry a severity:

- A UPC identifies a release, an ISRC identifies a recording. Tracks of
  the same release legitimately share one UPC, so a repeated UPC is an
  error only when it spans different releases, and a review note when
  there is no release column to tell.
- A repeated ISRC is not automatically an error: the same recording can
  appear on several releases. It is flagged for review, with titles.
- Missing or invalid identifiers are errors.

Usage: python3 catalog_check.py catalog.csv
Columns match case-insensitively with aliases: title/track,
release/album, isrc, upc/ean/barcode. Comma, semicolon and tab
delimiters are detected. Exit code 1 only when errors are found.
"""

import argparse
import csv
import json
import sys
from collections import defaultdict

from isrc import is_valid_isrc, normalize_isrc
from upc import is_valid_ean13, is_valid_upc

ALIASES = {
    "title": ("title", "track", "track title", "song"),
    "release": ("release", "album", "release title", "product"),
    "release_id": ("release_id", "release id", "product_id", "product id"),
    "isrc": ("isrc",),
    "upc": ("upc", "ean", "barcode", "upc/ean"),
}


def _columns(fieldnames):
    found = {}
    for name in fieldnames or []:
        if not name:
            continue
        key = name.strip().lower()
        for canonical, aliases in ALIASES.items():
            if key in aliases and canonical not in found:
                found[canonical] = name
    return found


def check(path):
    """Return findings as (severity, message): error or review."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        sample = f.read(4096)
        f.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        except csv.Error:
            dialect = csv.excel
        reader = csv.DictReader(f, dialect=dialect)
        cols = _columns(reader.fieldnames)
        rows = list(reader)

    def col(row, name):
        key = cols.get(name)
        return (row.get(key) or "").strip() if key else ""

    missing = [key for key in ("isrc", "upc") if key not in cols]
    if missing:
        return [("error", "Missing required columns: " + ", ".join(missing))]
    if not rows:
        return [("error", "Catalog contains no data rows")]

    findings = []
    upc_releases = defaultdict(set)
    upc_rows = defaultdict(int)
    upc_unidentified = defaultdict(int)
    isrc_titles = defaultdict(list)
    for r in rows:
        upc, isrc = col(r, "upc"), col(r, "isrc")
        if upc:
            upc_rows[upc] += 1
            identity = col(r, "release_id") if "release_id" in cols else col(r, "release")
            if identity:
                upc_releases[upc].add(identity)
            else:
                upc_unidentified[upc] += 1
        if isrc and is_valid_isrc(isrc):
            isrc_titles[normalize_isrc(isrc)].append(col(r, "title") or "(untitled)")

    for i, r in enumerate(rows, start=2):
        title = col(r, "title") or f"row {i}"
        upc, isrc = col(r, "upc"), col(r, "isrc")
        if not upc:
            findings.append(("error", f"{title}: missing UPC"))
        elif not (is_valid_upc(upc) or is_valid_ean13(upc)):
            findings.append(("error", f"{title}: invalid UPC {upc}"))
        if not isrc:
            findings.append(("error", f"{title}: missing ISRC"))
        elif not is_valid_isrc(isrc):
            findings.append(("error", f"{title}: invalid ISRC {isrc}"))

    for upc, releases in sorted(upc_releases.items()):
        if len(releases) > 1:
            findings.append(("error",
                f"UPC {upc} shared by different releases: "
                + ", ".join(sorted(releases))))
    for upc, count in sorted(upc_rows.items()):
        if count > 1 and upc_unidentified[upc] and (is_valid_upc(upc) or is_valid_ean13(upc)):
            findings.append(("review", f"UPC {upc} appears on {count} rows with incomplete release identity; add a complete release_id column to verify"))
    for isrc, titles in sorted(isrc_titles.items()):
        if len(titles) > 1:
            findings.append(("review",
                f"ISRC {isrc} appears {len(titles)} times "
                f"({', '.join(titles)}); legitimate for the same "
                "recording on several releases, an error when the "
                "recordings differ"))
    return findings


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate a music catalog CSV")
    parser.add_argument("catalog")
    parser.add_argument("--format", choices=("text", "json", "csv"), default="text")
    args = parser.parse_args(argv)
    try:
        results = check(args.catalog)
    except (OSError, UnicodeError, csv.Error) as exc:
        print(f"Unable to read catalog: {exc}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps([{"severity": s, "message": m} for s, m in results], ensure_ascii=False))
    elif args.format == "csv":
        writer = csv.writer(sys.stdout)
        writer.writerow(("severity", "message"))
        for severity, message in results:
            safe = "'" + message if message.lstrip().startswith(("=", "+", "-", "@")) else message
            writer.writerow((severity, safe))
    else:
        for severity, message in results:
            print(f"[{severity}] {message}")
        if not results:
            print("Catalog OK: no problems found.")
    return int(any(s == "error" for s, _ in results))


if __name__ == "__main__":
    sys.exit(main())
