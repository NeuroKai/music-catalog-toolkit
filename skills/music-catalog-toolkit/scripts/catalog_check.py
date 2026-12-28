"""Validate music catalog CSV files using context-aware identifier checks."""

import argparse
import codecs
import csv
import io
import json
import sys
from collections import defaultdict

from isrc import normalize_isrc
from upc import is_valid_ean13, is_valid_upc

DELIMITERS = (",", ";", "\t")
ALIASES = {
    "title": ("title", "track", "track title", "song", "track name"),
    "release": ("release", "album", "release title", "release_title", "product", "release name"),
    "release_id": ("release_id", "release id", "product_id", "product id"),
    "isrc": ("isrc", "track_isrc", "track isrc"),
    "upc": ("upc", "ean", "barcode", "upc/ean", "release upc"),
}
REQUIRED = ("isrc", "upc")


def _columns(header):
    names = [value.strip().lower() for value in header]
    return {key: [i for i, name in enumerate(names) if name in aliases]
            for key, aliases in ALIASES.items()}


def _header_start(stream):
    # The decoder consumes the encoding marker. Some exports repeat it.
    start = stream.tell()
    while stream.read(1) == "\ufeff":
        start = stream.tell()
    stream.seek(start)
    # Bound the probe to the longest quoted separator directive plus CRLF.
    first = stream.readline(9).rstrip("\r\n").lower()
    for delimiter in DELIMITERS:
        if first in (f"sep={delimiter}", f'"sep={delimiter}"'):
            return stream.tell(), (delimiter,)
    return start, DELIMITERS


def _readers(stream, start, delimiters):
    for delimiter in delimiters:
        stream.seek(start)
        parser = csv.reader(stream, delimiter=delimiter, strict=True)
        try:
            header = next((record for record in parser if record), [])
        except csv.Error:
            continue
        names = _columns(header)
        yield delimiter, header, names


def _valid_barcode(value):
    return is_valid_upc(value) or is_valid_ean13(value)


def _catalog_text(raw):
    prefix = raw.read(4)
    raw.seek(0)
    # UTF-32 LE shares its first two bytes with UTF-16 LE.
    if prefix.startswith((codecs.BOM_UTF32_LE, codecs.BOM_UTF32_BE)):
        raise UnicodeError("UTF-32 is unsupported. Export UTF-8 or UTF-16 with a BOM.")
    utf16 = prefix.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE))
    return io.TextIOWrapper(raw, encoding="utf-16" if utf16 else "utf-8-sig", newline="")


def check(path):
    """Return ordered findings for a UTF-8 or BOM-marked UTF-16 catalog."""
    with open(path, "rb") as raw:
        return _check_raw(raw)


def _check_raw(raw):
    with _catalog_text(raw) as stream:
        start, delimiters = _header_start(stream)
        candidates = list(_readers(stream, start, delimiters))
        if not candidates:
            raise csv.Error("Invalid CSV quoting in header")

        def rank(candidate):
            _, header, names = candidate
            return (sum(bool(names[k]) for k in REQUIRED),
                    sum(bool(positions) for positions in names.values()), len(header))

        delimiter, header, names = max(candidates, key=rank)
        if not header:
            return [("error", "Missing required columns: isrc, upc")]
        ambiguous = [key for key, positions in names.items() if len(positions) > 1]
        if ambiguous:
            return [("error", "Ambiguous columns: " + ", ".join(ambiguous))]
        missing = [key for key in REQUIRED if not names[key]]
        if missing:
            return [("error", "Missing required columns: " + ", ".join(missing))]

        columns = {key: positions[0] for key, positions in names.items() if positions}
        stream.seek(start)
        parser = csv.reader(stream, delimiter=delimiter, strict=True)
        records = (record for record in parser if record)
        next(records)
        return _check_records(records, len(header), columns)


def _check_records(records, width, columns):
    def col(row, name):
        return row[columns[name]].strip() if name in columns else ""

    findings = []
    upc_releases = defaultdict(set)
    upc_counts = defaultdict(int)
    upc_forms = defaultdict(set)
    incomplete_upcs = set()
    isrc_titles = defaultdict(list)
    has_records = False
    for number, record in enumerate(records, start=2):
        has_records = True
        if len(record) != width:
            findings.append(("error", f"Malformed CSV record {number}"))
            continue
        raw_title = col(record, "title")
        title = raw_title or f"row {number}"
        upc, isrc = col(record, "upc"), col(record, "isrc")
        if not upc:
            findings.append(("error", f"{title}: missing UPC"))
        else:
            valid = _valid_barcode(upc)
            if not valid:
                findings.append(("error", f"{title}: invalid UPC {upc}"))
            # Compare valid UPC-A and zero-prefixed EAN-13 as the same GTIN.
            # Retain the input spellings for reporting; never repair invalid values.
            key = upc.zfill(13) if valid else upc
            upc_forms[key].add(upc)
            upc_counts[key] += 1
            identity = col(record, "release_id" if "release_id" in columns else "release")
            if identity:
                upc_releases[key].add(identity)
            else:
                incomplete_upcs.add(key)
        if not isrc:
            findings.append(("error", f"{title}: missing ISRC"))
        else:
            try:
                key = normalize_isrc(isrc)
            except ValueError:
                findings.append(("error", f"{title}: invalid ISRC {isrc}"))
            else:
                isrc_titles[key].append(raw_title or "(untitled)")

    if not has_records:
        return [("error", "Catalog contains no data rows")]
    labels = {key: " / ".join(sorted(forms)) for key, forms in upc_forms.items()}
    for key in sorted(upc_releases, key=labels.__getitem__):
        releases = upc_releases[key]
        if len(releases) > 1:
            findings.append(("error", f"UPC {labels[key]} shared by different releases: "
                             + ", ".join(sorted(releases))))
    for key in sorted(incomplete_upcs, key=labels.__getitem__):
        count = upc_counts[key]
        if count > 1 and _valid_barcode(key):
            findings.append(("review", f"UPC {labels[key]} appears on {count} rows with incomplete "
                             "release identity; add a complete release_id column to verify"))
    for isrc, titles in sorted(isrc_titles.items()):
        if len(titles) > 1:
            findings.append(("review", f"ISRC {isrc} appears {len(titles)} times "
                             f"({', '.join(titles)}); legitimate for the same "
                             "recording on several releases, an error when the recordings differ"))
    return findings


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate a music catalog CSV")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("catalog", nargs="?", help="Path to a catalog CSV")
    source.add_argument("--stdin", action="store_true",
                        help="Read one catalog from standard input (up to 16 MiB)")
    parser.add_argument("--format", choices=("text", "json", "csv"), default="text")
    args = parser.parse_args(argv)
    try:
        if args.stdin:
            # Header detection rewinds the input. Buffer one bounded copy in memory.
            limit = 16 * 1024 * 1024
            data = sys.stdin.buffer.read(limit + 1)
            if len(data) > limit:
                parser.error("Standard input exceeds 16 MiB. Pass a file path instead.")
            results = _check_raw(io.BytesIO(data))
        else:
            results = check(args.catalog)
    except (OSError, UnicodeError, csv.Error) as exc:
        print(f"Unable to read catalog: {exc}", file=sys.stderr)
        return 2
    # Pipes and files can default to a legacy encoding. Let csv.writer own its line endings.
    if sys.stdout is sys.__stdout__ and not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8", newline="")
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
