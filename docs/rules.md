# Catalog validation rules

The command built from this source and the browser preview report the same ordered findings for inputs
the preview can open. The browser and the CLI, bundled checker and Action on
`main` accept UTF-8 with or without a BOM and UTF-16 with a little-endian or
big-endian BOM. UTF-32 with a BOM is rejected as an unsupported encoding,
not interpreted as CSV. Without a BOM, decoding uses strict UTF-8. Version 0.2.1
requires a UTF-8 copy. The browser and the checkers on `main` ignore repeated
BOMs at the very beginning of the file, before the header or a separator directive.
If 0.2.1 reports missing columns after a spreadsheet export, try exporting a new
UTF-8 copy with a single header row and no separator directive.
The preview limit is 2 million UTF-16 code units for
both files and pasted text. Use the CLI for larger catalogs.
Neither validates rights, registration,
distributor acceptance or whether links will carry across a migration.

## Input

**Using 0.2.1?** Use `release title` with a space. That version can miss a release conflict with `release_title`. [Check your installation with two tracks](upgrade.md).

Use comma, semicolon, or tab separators. Quoted fields may contain separators
and newlines; use two double quotes for a literal double quote inside a quoted
field. The first nonblank record is the header. Separator detection favors
recognized headers (required fields first); separator ties use comma,
semicolon, then tab. Physical blank lines are ignored. Record numbers count
logical records, including the header, not embedded line breaks.

For a missing or invalid identifier or a record with the wrong number of
fields, the browser shows the starting line in the text editor. Count from
1, including any separator directive, blank lines and newlines inside quoted
fields. Findings about multiple records have no single line. Downloaded JSON
keeps the CLI messages and logical record numbers.

| Column | Required | Accepted headers |
| --- | --- | --- |
| Track title | No | `title`, `track`, `track title`, `song`, `track name` |
| Release title | No | `release`, `album`, `release title`, `release_title`, `product`, `release name` |
| Release ID | No | `release_id`, `release id`, `product_id`, `product id` |
| ISRC | Yes | `isrc`, `track_isrc`, `track isrc` |
| UPC / EAN | Yes | `upc`, `ean`, `barcode`, `upc/ean`, `release upc` |

Headers are case-insensitive; headers and values are trimmed. Use only one
alias per field. Keep barcodes as text so leading zeros are not lost. Provide a
complete release ID column if different releases may share a title. A present
but empty release ID is unknown, not a fallback to release title.

### Release UPC and Track ISRC

Paste these rows into the [validator](https://neurokai.github.io/music-catalog-toolkit/)
and select **Validate**. Both tracks belong to the same release, so sharing the
barcode produces no findings. Change only the second `Paper Sun` to `Night Sky`
and validate again. Expect one error for a barcode shared by different releases.

```csv
Release Name,Release UPC,Track Name,Track ISRC
Paper Sun,036000291452,First Light,ZZAAA2600001
Paper Sun,036000291452,Last Light,ZZAAA2600002
```

These four headers work in the browser and the Toolkit checker on `main`.
For 0.2.1, replace the header line in a copy with `release,upc,title,isrc`.
Keep one column per field. For example, `UPC` and `Release UPC` together are ambiguous.

### Spreadsheet separator line

If your export begins with `sep=;`, paste this example into the
[browser validator](https://neurokai.github.io/music-catalog-toolkit/) and
select **Validate**. Expect zero errors and zero reviews.

```text
sep=;
title;isrc;upc
"First Light; Studio";ZZAAA2600001;036000291452
```

The browser and the checkers on `main` use the declared separator instead
of guessing. The first line must contain only `sep=` followed by a comma,
semicolon or actual tab. The prefix is case-insensitive. Double quotes around
the whole line are optional. The header still counts as record 1. For version 0.2.1,
remove the separator line from a UTF-8 copy before running the command.

### Example with aliases

The [semicolon example](https://raw.githubusercontent.com/NeuroKai/music-catalog-toolkit/main/examples/catalog-demo-semicolon.csv) covers every
column group with one header per field.

```csv
Track Title;Album;Product ID;ISRC;Barcode
"First Light; Studio";Paper Sun;demo-01;ZZ-AAA-26-00001;036000291452
```

Here `Track Title` supplies the recording title, `Album` the release title,
`Product ID` the release identity, `ISRC` the recording identifier and
`Barcode` the UPC. You can use `track_isrc` instead of `isrc`. Including both
headers produces an ambiguous column error, even if the values match.
Unrecognized headers such as `track_isrc_extra` are ignored.

### Map release and track titles before validation

Some catalog templates use `title` for the release and `track_title` for the
recording. This validator interprets `title` as the track title and does not
recognize `track_title`. For such a template, make a copy and rename ONLY the
headers: `title` to `release`, then `track_title` to `title`. Confirm the meaning
of each source column first. Do not rename `title` if it already denotes a track.

For example, this synthetic export produces one review (unknown release
identity) rather than a barcode conflict:

```csv
title,track_title,isrc,upc
Paper Sun,First Light,ZZAAA2600001,036000291452
Night Sky,Second Light,ZZAAA2600002,036000291452
```

After mapping the headers, the same rows produce one error because the same
barcode is assigned to distinct releases:

```csv
release,title,isrc,upc
Paper Sun,First Light,ZZAAA2600001,036000291452
Night Sky,Second Light,ZZAAA2600002,036000291452
```

Paste either sample into the [browser validator](https://neurokai.github.io/music-catalog-toolkit/)
or save it as UTF-8 CSV for the CLI. Preserve the original values and leading
zeros. If distinct releases can share a title, use a complete `release_id`
column instead of relying on titles. Use a catalog with one row per track on
each release, not a royalty statement with repeated transaction rows.

## Findings

| Severity | Rule |
| --- | --- |
| Error | Required identifier columns missing, duplicate aliases, or a header with no data records. |
| Error | A record has a different number of fields from the header. Identifier checks skip that malformed record. |
| Error | UPC/EAN is missing, is not 12 or 13 ASCII digits, or fails the check digit. |
| Error | ISRC is missing or does not have two ASCII letters, three ASCII alphanumerics and seven ASCII digits after removing whitespace and hyphens. Lowercase ASCII letters are accepted. |
| Error | The same valid UPC-A/EAN-13 identifier occurs under more than one known release identity (invalid exact duplicates can also be flagged). Several tracks with the same release identity may legitimately share a barcode. |
| Review | A valid barcode repeats and at least one of its release identities is missing. |
| Review | A normalized ISRC repeats. It can be legitimate when multiple releases use the same recording. |

Per-record findings appear first in input order. Conflicting UPCs, UPCs with
incomplete identities, and repeated ISRCs are then grouped and sorted within
each rule. The current source and browser compare valid 12-digit UPC-A and its
13-digit EAN representation with one additional leading zero as the same
identifier. Both spellings appear in a finding when both occur in the input.
Neither input is rewritten; invalid lengths and check digits still fail.
Version 0.2.1 compares exact strings and can miss a conflict between these
two representations. This is a release-identity check, not a substitute for
[checking exact spreadsheet values](https://neurokai.github.io/music-catalog-toolkit/roundtrip.html) or verifying assignment.

For example, paste these synthetic rows into the browser validator:

```csv
title,release_id,isrc,upc
First Light,demo-01,ZZAAA2600001,036000291452
Second Light,demo-02,ZZAAA2600002,0036000291452
```

Expect one error for distinct releases. Change `demo-02` to `demo-01`
for zero findings, or leave the second release ID blank for one review.
The same representation rule follows [the GTIN format guidance](https://support.gs1.org/support/solutions/articles/43000734386-are-all-gtins-unique-numbers-).

## Reports and exit status

[JSON example](https://raw.githubusercontent.com/NeuroKai/music-catalog-toolkit/main/examples/catalog-demo.report.json) ·
[CSV example](https://raw.githubusercontent.com/NeuroKai/music-catalog-toolkit/main/examples/catalog-demo.report.csv) ·
[Input](https://raw.githubusercontent.com/NeuroKai/music-catalog-toolkit/main/examples/catalog-demo.csv)

- The current source writes redirected JSON, CSV and text reports in UTF-8.
  Decode captured output as UTF-8. For the published 0.2.1 package in a virtual
  environment, use `python -I -X utf8 -m catalog_check catalog.csv --format json`
  if titles trigger `UnicodeEncodeError` when saving a report.
- JSON is an array of objects, each with `severity` (`error` or `review`) and
  `message` (string). The corresponding CSV columns are `severity,message`.
- Compare severities, not exact message text, when making gating decisions. A
  clean report is an empty JSON array or CSV with a header only.
- CSV messages starting with spreadsheet-control prefixes are escaped as text;
  the preview renders all findings as text, not markup.
- CLI exit code **0** means no errors (review findings may remain), **1** means
  validation errors were reported, and **2** means the CLI could not read or
  parse the input, or was invoked incorrectly. For exit 2, use standard error
  rather than trying to parse a report from standard output.
