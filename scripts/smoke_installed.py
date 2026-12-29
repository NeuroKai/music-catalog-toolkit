"""Exercise the installed console script outside the source checkout."""

import csv
import io
import json
import pathlib
import subprocess
import sys
import tempfile


def run(cli, catalog, output_format, cwd):
    return subprocess.run(
        [str(cli), str(catalog), "--format", output_format],
        cwd=cwd, capture_output=True, text=True, encoding="utf-8", check=False,
    )


def require(condition, case):
    # This check must also run under python -O and PYTHONOPTIMIZE.
    if not condition:
        raise SystemExit(f"Installed CLI check failed: {case}")


def check_exports(cli, cwd):
    """Fail if the installed package silently loses a release conflict."""
    path = cwd / "export.csv"
    for header in ("release_title", "release title"):
        path.write_text(
            f'track title,{header},isrc,barcode\n'
            '"Sol, ao vivo",Luz,ZZAAA2600001,036000291452\n'
            'Eco,Outro,ZZAAA2600003,036000291452\n', encoding="utf-8",
        )
        result = run(cli, path, "json", cwd)
        require(result.returncode == 1, f"{header} conflict exit code")
        findings = json.loads(result.stdout)
        require(len(findings) == 1 and findings[0]["severity"] == "error"
                and "shared by different releases" in findings[0]["message"],
                f"{header} conflict report")
    path.write_text("Track Name,Track ISRC,Release UPC\nBlue,USRC12600001,036000291452\n",
                    encoding="utf-8")
    result = run(cli, path, "json", cwd)
    require(result.returncode == 0 and json.loads(result.stdout) == [], "export aliases")
    print("Installed CLI: release conflicts and export headers passed")


def main():
    cli = pathlib.Path(sys.argv[1]).resolve()
    examples = pathlib.Path(__file__).resolve().parents[1] / "examples"
    with tempfile.TemporaryDirectory() as work:
        cwd = pathlib.Path(work)
        clean = cwd / "clean.csv"
        clean.write_text(
            'title;release_id;isrc;upc\n"Track; ""Live""\nMix";test;USRC12600001;036000291452\n',
            encoding="utf-8",
        )
        result = run(cli, clean, "json", cwd)
        require(result.returncode == 0 and json.loads(result.stdout) == [], "clean catalog")

        result = run(cli, examples / "catalog-demo.csv", "json", cwd)
        require(result.returncode == 1, "known findings (JSON) exit code")
        expected = json.loads((examples / "catalog-demo.report.json").read_text(encoding="utf-8"))
        require(json.loads(result.stdout) == expected, "known findings (JSON) content")

        result = run(cli, examples / "catalog-demo.csv", "csv", cwd)
        require(result.returncode == 1, "known findings (CSV) exit code")
        with (examples / "catalog-demo.report.csv").open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(io.StringIO(result.stdout, newline="")))
            require(rows == list(csv.DictReader(f)), "known findings (CSV) content")

        result = run(cli, cwd / "does-not-exist.csv", "json", cwd)
        require(result.returncode == 2 and result.stdout == ""
                and result.stderr.startswith("Unable to read catalog:"), "unreadable input")

        labeled = cwd / "literal-prefix.csv"
        labeled.write_text("title,isrc,upc\n +Intro,USRC12600001,\n", encoding="utf-8")
        result = run(cli, labeled, "csv", cwd)
        require(result.returncode == 1, "literal CSV prefix exit code")
        rows = list(csv.DictReader(io.StringIO(result.stdout)))
        require(len(rows) == 1 and rows[0].get("message") == "'+Intro: missing UPC", "literal CSV prefix")
        if "--check-exports" in sys.argv[2:]:
            check_exports(cli, cwd)
    print("Installed CLI: clean, findings, unreadable input, and literal CSV prefix passed")


if __name__ == "__main__":
    main()
