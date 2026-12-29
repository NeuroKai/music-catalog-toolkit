# Contributing

Issues and pull requests are welcome. Please keep changes small, add or update tests for behavior changes, and run the test suite before opening a pull request:

    python -m unittest discover -s tests -v

Metadata examples in issues should use fictional identifiers, never real catalog data from artists or labels.

## Updating the bundled migration checker

[Music Catalog Guard](https://github.com/NeuroKai/music-catalog-guard) is the source of the migration reader. [The snapshot manifest](verification/guard.json) records the reviewed commit and SHA-256 digests for the reader, its identifier helpers and two shared examples. The test suite checks those files offline, normalizing CRLF to LF.

Before updating the snapshot, review the upstream diff. Run both readers on the same synthetic examples, including quoted headers with repeated UTF-8 byte order marks. Compare exit codes and JSON. With `shared-isrc.csv` as source and `target.csv` as destination both readers should identify a missing single, even though the album still contains the recording. Update the commit and digests only after checking the files against the upstream revision. Record any intentional differences in the change description.
