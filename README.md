# music-catalog-toolkit

Open, dependency-free tools for independent artists, labels and distributors
who work with music catalogs every day and keep hitting the same metadata
problems: invalid ISRCs, duplicated UPCs, broken royalty splits and catalog
spreadsheets that get rejected by distributors.

Built and maintained by [NeuroKai](https://github.com/NeuroKai), a public lab
for AI x music infrastructure, from real digital distribution operations:
catalog migration, takedowns, duplicate detection and metadata quality.

## Tools

- `isrc.py` — validate and normalize ISRC codes (ISO 3901), with or without hyphens.
- `upc.py` — validate UPC/EAN barcodes with check-digit verification, the same
  check distributors run before accepting a release.
- `royalty.py` — royalty split simulation: given revenue and a list of
  participants with percentages, computes exact payouts in cents, no rounding drift.
- `catalog_check.py` — scan a catalog CSV export and report duplicated UPCs,
  duplicated ISRCs, missing identifiers and invalid codes before you upload
  to a distributor.

## Why this exists

Music is one of the largest creative industries, yet almost no open tooling
exists for its metadata and royalty layers. A single duplicated UPC can block
a catalog migration; a wrong ISRC can send royalties to the wrong recording.
These small, boring, correct tools are the infrastructure independent music
actually needs.

## Usage

```bash
python3 catalog_check.py my_catalog.csv
python3 -m doctest isrc.py upc.py royalty.py -v
```

No dependencies. Python 3.9+.

## Install from source and generate reports

```bash
python -m pip install .
music-catalog-check examples/catalog-demo.csv --format json
music-catalog-check examples/catalog-demo.csv --format csv
```

Exit codes: 0 for no errors (review notes may remain), 1 for errors, 2 for invalid CLI usage or unreadable input. Include a complete `release_id` column to distinguish separate releases with identical titles. Format checks do not prove identifier assignment or ownership. The browser demo is a limited preview; use the Python CLI for quoted CSV and full catalog checks. Royalty splits must total exactly 100 percent; amounts are nonnegative integer cents.

See [CONTRIBUTING.md](CONTRIBUTING.md) for reproducible bug reports using synthetic data.

## License

MIT
