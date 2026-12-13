# AGENTS.md

Guidance for AI agents and automated contributors working in this repository.

- Deterministic core: validation and money math stay in tested code. Never replace a calculation with a model estimate.
- Synthetic data only in tests, examples and docs. Never commit real catalogs, statements, contracts or personal data.
- No vendor names in code, docs or examples. Keep distributor and platform references generic.
- Run the test suite before proposing changes: `python3 -m unittest discover -s tests`.
- Small, reviewable changes with tests for behavior changes. Conventional commit messages.
- Do not change the license, rename the project or add telemetry.
