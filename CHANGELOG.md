# Changelog

## 0.3.0

**Upgrade note for automated checks.** A barcode shared across different
`release_title` values now fails the check (exit 1) when no release ID is
present. The same CSV could produce only a review (exit 0) in 0.2.1.
Use a single title column and a complete release ID when available.
Thanks to [purna-dev](https://github.com/NeuroKai/music-catalog-toolkit/pull/22)
for the fix. [Compare both versions](docs/upgrade.md).

The Python package contains the CLI, identifier helpers and split calculator.
Browser, Action and skill changes below ship in the repository.

- The bundled migration checker now reads repeated UTF-8 byte order marks before quoted CSV headers. Thanks to [willren5](https://github.com/NeuroKai/music-catalog-guard/pull/5) for the upstream fix.

- The CLI and bundled checker accept one catalog of up to 16 MiB from standard input with `--stdin`.

- The Toolkit CLI, bundled checker, Action and browser recognize `Release Name`, `Release UPC`, `Track Name` and `Track ISRC`. Files with multiple headers for the same field now need a single unambiguous column.

- The browser, CLI, bundled catalog checker and Action recognize a leading spreadsheet separator line such as `sep=;` before the CSV header.

- Catalog conflict checks compare a valid UPC-A and the equivalent zero-prefixed EAN-13 without rewriting either value; findings retain both input spellings.

- The CLI, bundled checker and Action now read UTF-16 catalog exports with a byte order mark, including tab-separated files.

- The bundled migration auditor accepts the same ISRC headers as the standalone tool. Thanks to [Eljees](https://github.com/NeuroKai/music-catalog-guard/pull/3) for the upstream fix.
- The live validator includes Portuguese and Spanish controls and findings, and a standalone download for offline checks. JSON messages remain in English.
- The CLI, bundled checker and browser now accept `track_isrc` as an alias for `isrc`. Supplying both headers is an error even if their values agree. Thanks to [AAD0098](https://github.com/NeuroKai/music-catalog-toolkit/pull/17) for the contribution.

## v0.2.1

**Release clarification.** The original release description referred to ISWC normalization, accent-insensitive duplicate titles, `validate_csv`, and a waterfall benchmark. Those features are absent from [this tag](https://github.com/NeuroKai/music-catalog-toolkit/tree/v0.2.1). The catalog benchmark is [scripts/benchmark_catalog.py](https://github.com/NeuroKai/music-catalog-toolkit/blob/v0.2.1/scripts/benchmark_catalog.py). Whitespace-only identifiers are treated as missing.

The tag includes local browser file import, JSON export, the reusable catalog action and a corrected build configuration. The wheel contains the Python checker, identifier helpers and split calculator. The site, action and examples live in the repository.

Aligned CLI and browser CSV parsing and validation, including quoted fields and semicolon-delimited input. Added validation rule documentation, machine-readable report examples, a reproducible synthetic benchmark (1k, 10k and 100k rows) and an independent verification checklist. Installed-wheel smoke checks across supported Python versions.

## v0.2.0
Agent Skills packaged (music-catalog-toolkit, music-catalog-guard migration auditor), optional local MCP tools, synthetic migration benchmark, quoted CSV support in browser preview, hardened validation and royalty arithmetic, wheels verified across Python versions, updated visual identity.

## v0.1.0

Initial public release. ISRC/UPC validation, royalty split simulation and catalog duplicate detection.
