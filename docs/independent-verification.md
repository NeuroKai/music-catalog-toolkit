# Verify the published catalog checker

## Without a repository checkout

Use a fresh Python 3.9+ environment. In a new folder, save the [two-track sample](https://neurokai.github.io/catalog-checks/catalog.csv) as `catalog.csv`. Then run these commands from that folder.

```sh
python -m pip install music-catalog-toolkit==0.2.1
music-catalog-check catalog.csv --format json
```

Expect `[]` and exit 0. With 0.2.1 use `isrc`. The `track_isrc` alias was added after this release.

## Compare with the browser

1. Open the [validator](https://neurokai.github.io/music-catalog-toolkit/) and choose **Error example**. Expect three errors and one review. **Clean example** should yield zero for both.
2. For CLI parity, run the [tagged synthetic input](https://github.com/NeuroKai/music-catalog-toolkit/blob/v0.2.1/examples/catalog-demo.csv) and compare the JSON with [the expected report](https://github.com/NeuroKai/music-catalog-toolkit/blob/v0.2.1/examples/catalog-demo.report.json). This catalog intentionally exits 1.
3. [Report your findings](https://github.com/NeuroKai/music-catalog-toolkit/issues/4) with the version, environment, example, expected result and observed result. Omit real catalogs, local paths, credentials and account names.

## Reproduce the wheel verification

The [release workflow](https://github.com/NeuroKai/music-catalog-toolkit/actions/runs/51233144140) records the wheel digest. The [installation workflow](../.github/workflows/verify-package.yml) uses that digest and runs the installed executable outside the source tree. To reproduce it from this checkout in a separate environment:

```sh
python -m pip install --no-deps --only-binary=:all: --require-hashes -r verification/release.txt
python scripts/smoke_installed.py "$(command -v music-catalog-check)"
```
