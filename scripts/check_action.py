"""Validate a checked-out CSV without copying its records to CI logs."""
import csv
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from catalog_check import check


def main():
    try:
        root = Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
        relative = Path(os.environ["CATALOG_FILE"])
        path = (root / relative).resolve(strict=True)
        if relative.is_absolute() or not path.is_relative_to(root) or not path.is_file():
            raise ValueError
        if path.stat().st_size > 16 * 1024 * 1024:
            print("Catalog exceeds the 16 MiB limit. Use the local CLI.", file=sys.stderr)
            return 2
        findings = check(path)
    except (KeyError, OSError, ValueError, RuntimeError, csv.Error):
        print("Cannot read catalog. Check workspace path, encoding (UTF-8 or UTF-16 with BOM) "
              "and CSV quoting.", file=sys.stderr)
        return 2

    errors = sum(level == "error" for level, _ in findings)
    reviews = sum(level == "review" for level, _ in findings)
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        print(f"errors={errors}", file=output)
        print(f"reviews={reviews}", file=output)
    print(f"Catalog check: {errors} errors, {reviews} for review.")
    return int(errors > 0)


if __name__ == "__main__":
    sys.exit(main())
