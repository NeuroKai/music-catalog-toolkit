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
        assert result.returncode == 0 and json.loads(result.stdout) == [], result

        result = run(cli, examples / "catalog-demo.csv", "json", cwd)
        assert result.returncode == 1, result
        expected = json.loads((examples / "catalog-demo.report.json").read_text(encoding="utf-8"))
        assert json.loads(result.stdout) == expected, result

        result = run(cli, examples / "catalog-demo.csv", "csv", cwd)
        assert result.returncode == 1, result
        with (examples / "catalog-demo.report.csv").open(newline="", encoding="utf-8") as f:
            assert list(csv.DictReader(io.StringIO(result.stdout, newline=""))) == list(csv.DictReader(f)), result

        result = run(cli, cwd / "does-not-exist.csv", "json", cwd)
        assert result.returncode == 2 and result.stdout == "" and result.stderr.startswith("Unable to read catalog:"), result

        labeled = cwd / "literal-prefix.csv"
        labeled.write_text("title,isrc,upc\n +Intro,USRC12600001,\n", encoding="utf-8")
        result = run(cli, labeled, "csv", cwd)
        assert result.returncode == 1, result
        assert list(csv.DictReader(io.StringIO(result.stdout)))[0]["message"] == "'+Intro: missing UPC", result
    print("Installed CLI: clean, findings, unreadable input, and literal CSV prefix passed")


if __name__ == "__main__":
    main()
