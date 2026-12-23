# Independent release verification

This checklist is for someone outside the development team. Use the
[synthetic example](../examples/catalog-demo.csv), not a real export. Do not
share contact details, credentials, or private catalog information.

1. Note the toolkit version or commit, OS, Python version, and (if used)
   browser version; leave out account names and local file paths.
2. Follow the README installation steps in a new virtual environment.
3. Run `music-catalog-check examples/catalog-demo.csv --format json`, compare
   the report with the [expected output](../examples/catalog-demo.report.json),
   and note the command's exit code. The supplied example should exit 1.
4. Paste the same synthetic input in the preview. Check that the findings
   match in order and severity.
5. Share the exact command, redacted environment metadata, expected and
   actual findings, and a minimal synthetic fixture if anything differs.
   Reports that confirm the expected behavior are useful too.
