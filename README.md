<p align="center"><a href="https://github.com/NeuroKai"><img src="https://raw.githubusercontent.com/NeuroKai/NeuroKai/main/brand/social-catalog-toolkit.svg" alt="Music Catalog Toolkit | NeuroKai" width="100%"></a></p>

# Music Catalog Toolkit

**Catch barcode conflicts before a catalog migration.** Two tracks on one release can share a UPC. If the same barcode points to two releases, the checker flags an error. Run it in your browser, from Python or in CI.

[Try two tracks](https://neurokai.github.io/music-catalog-toolkit/?example=clean#en) · [Compare the CSV headers that change the result](https://neurokai.github.io/music-catalog-toolkit/upgrade.html) · [See an external test and the maintainer response](https://github.com/NeuroKai/music-catalog-toolkit/issues/4#issuecomment-8177138919)

[![PyPI](https://img.shields.io/pypi/v/music-catalog-toolkit)](https://pypi.org/project/music-catalog-toolkit/) [![CI](https://github.com/NeuroKai/music-catalog-toolkit/actions/workflows/tests.yml/badge.svg)](https://github.com/NeuroKai/music-catalog-toolkit/actions/workflows/tests.yml)

[Try the browser preview](https://neurokai.github.io/music-catalog-toolkit/) · [Latest releases](https://github.com/NeuroKai/music-catalog-toolkit/releases) · [CI results](https://github.com/NeuroKai/music-catalog-toolkit/actions) · [Report an issue](https://github.com/NeuroKai/music-catalog-toolkit/issues)

**Open the validator** · [English](https://neurokai.github.io/music-catalog-toolkit/#en) · [Português](https://neurokai.github.io/music-catalog-toolkit/#pt) · [Español](https://neurokai.github.io/music-catalog-toolkit/#es)

## Try a catalog in 60 seconds

[Watch the 16-second before and after](https://neurokai.github.io/music-catalog-toolkit/community-review.html) · A reviewer asked to highlight both tracks in a repeated ISRC warning. Click the gold review in the sample CSV to try it.

1. [Open the validator](https://neurokai.github.io/music-catalog-toolkit/). The built-in CSV has **3 errors and 1 review**. No account or installation required.
2. [Can two tracks share a UPC?](https://neurokai.github.io/music-catalog-toolkit/?example=clean) Yes, when they belong to the same release. Expect zero findings. Change the second `demo-01` to `demo-02` and validate again to see one barcode conflict.
3. Releasing a single again on an album? [Try the same ISRC on both releases](https://neurokai.github.io/music-catalog-toolkit/?example=single). Expect one review and zero errors. Confirm it is the same recording before changing any codes.
4. Open a local CSV (UTF-8 or UTF-16 with BOM) or paste rows. Download the JSON report for follow-up. Reports can contain titles and identifiers. Keep private reports local.

For offline use, choose **Download offline validator** on the page. The standalone HTML file includes the validation engine and synthetic examples. Opening links to documentation still requires a connection. The interface and findings follow the selected language, while JSON exports always match the English CLI format.

**Walkthrough** · [English](docs/quickstart.md#english) · [Português](docs/quickstart.md#português) · [Español](docs/quickstart.md#español) · [Supported column names](docs/rules.md#input)

## Does your spreadsheet keep leading zeros?

[Check a two-track CSV](https://neurokai.github.io/music-catalog-toolkit/roundtrip.html) · [Português](https://neurokai.github.io/music-catalog-toolkit/roundtrip.html#pt) · [Español](https://neurokai.github.io/music-catalog-toolkit/roundtrip.html#es)

Export the fictional sample through your spreadsheet, then compare the saved copy locally. One barcode still passes its check digit after losing a zero. This test checks the exact text, including the release IDs. Use only the supplied sample.

Both browser tools accept UTF-16 text with a byte order mark (BOM), including tab-separated exports. Try opening the same saved sample in the [validator](https://neurokai.github.io/music-catalog-toolkit/). An unchanged sample produces zero findings. The CLI, bundled checker and Action on `main` can read the same file. For version 0.2.1, export a UTF-8 copy.

## Which version should I use?

| Need | Use |
| --- | --- |
| A check that recognizes `release_title` | [Current source build (0.3.0)](#run-from-a-source-checkout) or [live validator](https://neurokai.github.io/music-catalog-toolkit/). For the older 0.2.1 pin, use `release title` with a space. |
| A reproducible baseline | [0.2.1](https://pypi.org/project/music-catalog-toolkit/0.2.1/) with an `isrc` column. [Verified scope and corrections](CHANGELOG.md#v021) |
| An export with [`Track ISRC` and `Release UPC`](https://neurokai.github.io/music-catalog-toolkit/rules.html#release-upc-and-track-isrc) or `track_isrc` | [Live validator](https://neurokai.github.io/music-catalog-toolkit/) or a checkout of the current source. Use one column per field. |
| A reproducible automation example | [Sample CSV and workflow](https://neurokai.github.io/catalog-checks/) |

[Identify the package, checkout, or Action you tested](docs/independent-verification.md#record-what-you-ran) when reporting a difference.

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

Catalog migrations and delivery workflows need reproducible metadata checks.
Tracks on a single release legitimately share a UPC, and recordings can reuse
an ISRC across releases. This toolkit helps flag issues for review; it does
not confirm identifier ownership, assignment or acceptance by a distributor.

## Usage

### Try the CLI without cloning

If you have `uvx`, save the [two-track sample](https://neurokai.github.io/catalog-checks/catalog.csv) as `catalog.csv` and run this in the same folder. The first run can download the package into an isolated environment.

```sh
uvx --from music-catalog-toolkit==0.2.1 music-catalog-check catalog.csv --format json
```

Expect `[]` and exit 0. The package name follows `--from` because the command is named `music-catalog-check`. [Change one field to test a barcode conflict](docs/independent-verification.md#check-the-result).

## Install

For repeated checks, [create an isolated environment and check two tracks without activation](https://github.com/NeuroKai/music-catalog-toolkit/blob/main/docs/independent-verification.md#install-without-activation). This also works when your shell cannot find `music-catalog-check` on `PATH`.

If you already activated a fresh Python 3.9+ virtual environment, use these commands.

```bash
python -m pip install music-catalog-toolkit==0.2.1
music-catalog-check --help
```

[Verify the installed package](docs/independent-verification.md) or [inspect the clean installation check](https://github.com/NeuroKai/music-catalog-toolkit/actions/workflows/verify-package.yml).

### Run from a source checkout

From the repository root, run the scripts directly or install the current source with `python -m pip install .` in a fresh virtual environment. The source build reports 0.3.0. The commands above deliberately reproduce the 0.2.1 baseline. [Check your version and compare exit codes](https://neurokai.github.io/music-catalog-toolkit/upgrade.html).

```bash
python3 catalog_check.py my_catalog.csv
python3 -m doctest isrc.py upc.py royalty.py -v
```

No runtime dependencies. The test matrix covers Python 3.9 through 3.14.

## Generate reports

[Comma-separated demo](examples/catalog-demo.csv) · [Semicolon demo](examples/catalog-demo-semicolon.csv)

Run these commands from the repository root with the CLI installed. The first two commands intentionally exit 1. The third prints `[]` and exits 0.

```bash
music-catalog-check examples/catalog-demo.csv --format json
music-catalog-check examples/catalog-demo.csv --format csv
music-catalog-check examples/catalog-demo-semicolon.csv --format json
```

Exit codes: 0 for no errors (review notes may remain), 1 for errors, 2 for invalid CLI usage or unreadable input. Include a complete `release_id` column to distinguish separate releases with identical titles. Format checks do not prove identifier assignment or ownership. The browser demo is a limited preview; use the Python CLI for full catalog checks. Royalty splits must total exactly 100 percent; amounts are nonnegative integer cents.

See the [validation rules and output examples](docs/rules.md) and [synthetic benchmark](docs/benchmark.md).

### Pipe a CSV into the checker

With a checkout of `main`, use `--stdin` to validate the output of another command without saving an intermediate CSV. From the repository root, try this synthetic example in a POSIX shell.

```sh
printf 'title,isrc,upc\nFirst Light,ZZAAA2600001,036000291452\n' | python3 catalog_check.py --stdin --format json
```

Expect `[]` and exit 0. Change the last digit of the barcode to `3` to get one error and exit 1. The checker buffers one catalog in memory until the pipe closes. Input over 16 MiB exits 2 without a report. For larger catalogs or the published 0.2.1 package, pass a file path instead.

## Check a catalog in CI

Use the [composite action](action.yml) after checkout on a Linux runner with Python 3.9+ and Bash. This example pins a revision that recognizes `release_title` and includes job summaries. To try it from another repository, save the [valid sample CSV](https://raw.githubusercontent.com/NeuroKai/music-catalog-toolkit/v0.2.1/examples/catalog-demo-semicolon.csv) at the path shown below. For your own file, set `catalog` to its path relative to the checked-out workspace. No package installation is required.

```yaml
- name: Check catalog
  id: catalog
  uses: NeuroKai/music-catalog-toolkit@7e3f776629b8969c9df4948fdb8aae58aa46fd3b
  with:
    catalog: examples/catalog-demo-semicolon.csv
```

The step returns `errors` and `reviews` counts. Errors fail the check. Review-only reports pass. Invalid paths, unreadable CSV and files over 16 MiB fail without counts. The checker logs aggregate counts only. Runner logs can include the configured path. Use only approved data on your runner, keep confidential exports out of public repositories and inspect detailed findings locally. See the [executable example](.github/workflows/tests.yml) for both outcomes.

The valid sample passes with `errors=0` and `reviews=0`. Try the [sample with known findings](https://raw.githubusercontent.com/NeuroKai/music-catalog-toolkit/v0.2.1/examples/catalog-demo.csv) with its own path to see a failed check with `errors=3` and `reviews=1`. If a later step reads these counts even when validation fails, set `if: ${{ !cancelled() }}` on that reporting step and handle empty outputs. Keep the catalog step's failure so the job still reports errors.

### Read counts in the job summary

The pinned Action adds aggregate counts to the workflow run summary when the runner provides `GITHUB_STEP_SUMMARY`. [Inspect the summary code](scripts/check_action.py). No extra permissions or reporting step are needed.

Try these synthetic files from this repository, one at a time. The summary omits paths, titles and identifiers.

| Input | Errors | For review | Step |
| --- | ---: | ---: | --- |
| [Clean catalog](examples/catalog-demo-semicolon.csv) | 0 | 0 | Pass |
| [Single and album](examples/single-album.csv) | 0 | 1 | Pass |
| [Known errors](examples/catalog-demo.csv) | 3 | 1 | Fail |

An unreadable or oversized input shows **Not checked** instead of zero counts. If the summary is unavailable, use the step outputs and status. Missing counts never mean a clean catalog.

## Help validate the toolkit

[Run a two-track check](https://neurokai.github.io/music-catalog-toolkit/upgrade.html) and [report the result](https://github.com/NeuroKai/music-catalog-toolkit/issues/4), even if it matches. Include the version or commit, fictional headers, expected and observed results. If you use the checker regularly, what step does it help you decide? [See the verification checklist](docs/independent-verification.md).

Use invented examples only. Omit real titles, identifiers, paths and private catalog files.

## License

MIT

## Agent Skills

Install by copying the complete skill directory into `~/.agents/skills/` (Codex) or `~/.claude/skills/` (Claude Code), after reviewing it. Start a new agent session.

- [Music Catalog Toolkit](skills/music-catalog-toolkit/SKILL.md): deterministic catalog checks and identifiers.
- [Music Catalog Guard](skills/music-catalog-guard/SKILL.md): compare migration snapshots and produce evidence reports (experimental).
