# Verify the published catalog checker

## Without a repository checkout

In a new folder, save the [two-track sample](https://neurokai.github.io/catalog-checks/catalog.csv) as `catalog.csv`. Choose one method and run it from that folder.

**One run with uvx**. Use `--from` to select the package separately from the executable.

```sh
uvx --from music-catalog-toolkit==0.2.1 music-catalog-check catalog.csv --format json
```

**With pip**. Start in a fresh Python 3.9+ virtual environment.

```sh
python -m pip install music-catalog-toolkit==0.2.1
music-catalog-check catalog.csv --format json
```

## Check the result

Starting with the original sample each time, make one edit in a text editor, save as UTF-8 and rerun the check.

| Change to the sample | Expected JSON | Exit |
| --- | --- | --- |
| None | `[]` | 0 |
| Change only the second track's product ID from `demo-01` to `demo-02` | One `error` for a barcode shared by different releases | 1 |
| Change only the second ISRC from `ZZ-AAA-26-00002` to `ZZ-AAA-26-00001` | One `review` for a repeated ISRC | 0 |

If `uvx` says the executable is not provided, the checker never ran. Use the full command above. A catalog conflict also exits 1, but prints a JSON report.

With 0.2.1 use `isrc`. The `track_isrc` alias was added after this release.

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
