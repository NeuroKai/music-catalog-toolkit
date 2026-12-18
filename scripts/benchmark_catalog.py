"""Measure end-to-end CLI validation of deterministic, synthetic catalogs."""

import argparse
import csv
import json
import pathlib
import platform
import statistics
import subprocess
import sys
import tempfile
import time


SIZES = (1000, 10000, 100000)


def make_catalog(path, count):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, delimiter=";")
        writer.writerow(("title", "release_id", "isrc", "upc"))
        for i in range(count):
            writer.writerow((f'Track {i}; "demo"', "synthetic-release",
                             f"ZZ{(i // 100000):03d}26{(i % 100000):05d}",
                             "" if i % 1000 == 999 else "036000291452"))


def measure(cli, working_dir, rows, repeats):
    catalog = working_dir / "benchmark.csv"
    make_catalog(catalog, rows)
    samples = []
    for _ in range(repeats):
        started = time.perf_counter()
        result = subprocess.run(
            [*cli, str(catalog), "--format", "json"],
            cwd=working_dir, capture_output=True, text=True, encoding="utf-8", check=False,
        )
        samples.append(time.perf_counter() - started)
        if result.returncode != 1:
            raise RuntimeError(f"Unexpected status {result.returncode}: {result.stderr}")
        findings = json.loads(result.stdout)
        if (len(findings) != rows // 1000 or any(
            finding["severity"] != "error" or not finding["message"].endswith(": missing UPC")
            for finding in findings
        )):
            raise RuntimeError(f"Unexpected findings at {rows} rows")
    return {
        "rows": rows, "bytes": catalog.stat().st_size, "findings": len(findings),
        "min_seconds": round(min(samples), 4),
        "median_seconds": round(statistics.median(samples), 4),
        "max_seconds": round(max(samples), 4),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repeats", type=int, default=5)
    p.add_argument("--cli", type=pathlib.Path, help="Path to installed music-catalog-check")
    args = p.parse_args()
    if not 1 <= args.repeats <= 30:
        p.error("--repeats must be between 1 and 30")
    repo = pathlib.Path(__file__).resolve().parents[1]
    cli = [str(args.cli.resolve())] if args.cli else [sys.executable, str(repo / "catalog_check.py")]
    with tempfile.TemporaryDirectory() as work:
        rows = [measure(cli, pathlib.Path(work), n, args.repeats) for n in SIZES]
    print(json.dumps({
        "python": platform.python_version(), "system": platform.system(),
        "machine": platform.machine(), "repeats": args.repeats,
        "entry_point": "installed wheel" if args.cli else "source",
        "results": rows,
    }, indent=2))


if __name__ == "__main__":
    main()
