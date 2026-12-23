# Synthetic benchmark

Build the wheel and install it in an isolated environment. Run from the
repository root (POSIX shell, Python 3.9+):

```bash
python -m pip wheel --no-deps --wheel-dir dist .
python -m venv .venv/wheel-check
.venv/wheel-check/bin/python -m pip install --no-deps --no-index dist/*.whl
python scripts/smoke_installed.py .venv/wheel-check/bin/music-catalog-check
python scripts/benchmark_catalog.py --cli .venv/wheel-check/bin/music-catalog-check --repeats 5
```

The benchmark generates UTF-8 semicolon-delimited catalogs with quoted titles
and unique synthetic recording codes. One row per thousand is missing a
barcode; other rows share a valid example barcode under one synthetic release
ID. It runs the actual CLI in a fresh process outside the checkout, captures
JSON, checks the exit code and finding count, and reports min/median/max
wall-clock seconds. Timing includes process startup, file reading, validation
and report serialization; it excludes fixture creation and checks run by the
benchmark harness. No production data is used.

Representative Linux x86-64 cloud run using Python 3.12.16, one installed
wheel, five runs per size:

| Rows | Input bytes | Expected findings | Min (s) | Median (s) | Max (s) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | 66,905 | 1 | 0.0176 | 0.0181 | 0.0199 |
| 10,000 | 678,797 | 10 | 0.0421 | 0.0434 | 0.0499 |
| 100,000 | 6,887,717 | 100 | 0.2930 | 0.2987 | 0.3278 |

These are sample results, not performance guarantees. Datasets with many
repeated recordings or errors can produce much larger reports.
