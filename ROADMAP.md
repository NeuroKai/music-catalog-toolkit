# Roadmap

## Shipped
- [v0.3.0](https://github.com/NeuroKai/music-catalog-toolkit/releases/tag/v0.3.0) adds spreadsheet header support, UTF-16 input, standard input and stricter release conflict checks. [Check your export before upgrading](docs/upgrade.md).
- v0.2.0 released, with context-aware catalog checks, error/review severities, a synthetic demo catalog with known errors and expected output, and a CLI with JSON and CSV report output
- Installable Python package on PyPI: `pip install music-catalog-toolkit`
- Project homepage and browser demo at https://neurokai.github.io/music-catalog-toolkit/
- Agent skill packaging over the same deterministic core

## Available on main

- Local browser CSV import, synthetic examples and JSON download
- Installed CLI checks across supported Python versions
- Experimental migration comparison and optional local MCP adapter

## Next
- Keep release checks aligned across the installed wheel, browser and CI using the [two-release comparison](docs/upgrade.md).
- Collect synthetic examples of catalog exports that do not map cleanly to current fields. [Share a result](https://github.com/NeuroKai/music-catalog-toolkit/issues/4).
- Required-field and missing-metadata rules, configurable rule sets

## Later
- XLSX input, large-file streaming
- Credits and contributor metadata analysis

Rules are documented with their origin: official standard, common practice, platform-specific, or hypothesis. No compliance claim is made without demonstrated conformity.
