# Verify the published catalog checker

## Without a repository checkout

For a one-time check, save the [two-track sample](https://neurokai.github.io/catalog-checks/catalog.csv) as `catalog.csv` in a new folder. Run the command below from that folder. For repeated checks, [install with pip](#install-without-activation).

**One run with uvx**. Use `--from` to select the package separately from the executable.

```sh
uvx --from music-catalog-toolkit==0.3.0 music-catalog-check catalog.csv --format json
```

## Install without activation

In a new folder containing only the [sample catalog.csv](https://neurokai.github.io/catalog-checks/catalog.csv), choose one block for Python 3.9 or later. Each uses the environment's own executables. You can skip `Activate.ps1` and leave your shell settings unchanged.

**Linux and macOS**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install music-catalog-toolkit==0.3.0
.venv/bin/music-catalog-check catalog.csv --format json
```

**Windows (PowerShell or cmd)**

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install music-catalog-toolkit==0.3.0
.\.venv\Scripts\music-catalog-check.exe catalog.csv --format json
```

Expect `[]` and exit code 0. For each test below, rerun only the last line of your block from the same folder. If the shell cannot find the command, check that you kept the path starting with `.venv` or `.\.venv`.

## If pip reports an externally managed environment

`externally-managed-environment` means the package installer is targeting a Python
installation managed by your operating system or package manager. Run the
[isolated installation commands above](#install-without-activation) from the sample
folder. Use the full `.venv/bin/python` path for the install step on Linux or macOS.

If `python3 -m venv .venv` fails because `ensurepip` is unavailable, follow your
distribution's instructions for adding virtual environment support to that Python.
You can also [validate the same sample in your browser](https://neurokai.github.io/music-catalog-toolkit/?example=clean#en)
and expect zero findings.

### Python gerenciado pelo sistema

Se o pip mostrar `externally-managed-environment`, instale com
[os comandos do ambiente virtual](#instalar-sem-ativar-o-ambiente-virtual). Use o Python
da pasta `.venv` na etapa de instalação. Se o ambiente virtual falhar por
falta de `ensurepip`, consulte a documentação da sua distribuição.

Você pode [validar o mesmo exemplo no navegador em português](https://neurokai.github.io/music-catalog-toolkit/?example=clean#pt).
Espere zero erros e zero revisões.

### Python administrado por el sistema

Si pip muestra `externally-managed-environment`, sigue
[los pasos del entorno virtual](#instalar-sin-activar-el-entorno-virtual). Usa el Python
de la carpeta `.venv` para instalar. Si falla la creación del entorno por
falta de `ensurepip`, consulta la documentación de tu distribución.

También puedes [validar el mismo ejemplo en el navegador en español](https://neurokai.github.io/music-catalog-toolkit/?example=clean#es).
El resultado debe indicar cero errores y cero revisiones.

## Check the result

Starting with the original sample each time, make one edit in a text editor, save as UTF-8 and rerun the check.

| Change to the sample | Expected JSON | Exit |
| --- | --- | --- |
| None | `[]` | 0 |
| Change only the second track's product ID from `demo-01` to `demo-02` | One `error` for a barcode shared by different releases | 1 |
| Change only the second ISRC from `ZZ-AAA-26-00002` to `ZZ-AAA-26-00001` | One `review` for a repeated ISRC | 0 |
| Append `;extra` to the second track's line | One `error` with the message `Malformed CSV record 3` | 1 |
| Append `;"extra` to the second track's line, leaving the quote open | No JSON. The CLI reports `Unable to read catalog` on standard error. | 2 |

Check the exit code immediately with `echo $?` on Linux or macOS,
`$LASTEXITCODE` in PowerShell, or `echo %ERRORLEVEL%` in cmd. An extra field
produces a finding because the record can still be read. An unclosed quote
prevents the checker from reading the full catalog. On exit 2, read standard
error before retrying.

If `uvx` says the executable is not provided, the checker never ran. Use the full command above. A catalog conflict also exits 1, but prints a JSON report.

Use one ISRC column. The 0.3.0 checker recognizes `isrc`, `track_isrc` and `Track ISRC`. For 0.2.1 use `isrc`.

## Compare with the browser

1. Open the [validator](https://neurokai.github.io/music-catalog-toolkit/) and choose **Error example**. Expect three errors and one review. **Clean example** should yield zero for both.
2. For CLI parity, run the [tagged synthetic input](https://github.com/NeuroKai/music-catalog-toolkit/blob/v0.3.0/examples/catalog-demo.csv) and compare the JSON with [the expected report](https://github.com/NeuroKai/music-catalog-toolkit/blob/v0.3.0/examples/catalog-demo.report.json). This catalog intentionally exits 1.
3. [Report your findings](https://github.com/NeuroKai/music-catalog-toolkit/issues/4) with the installation source, environment, example, expected result and observed result. Omit real catalogs, local paths, credentials and account names.

## Compare the Python and JavaScript engines

From the repository root, with Python 3.9 or later and Node.js on your path, run:

```sh
node --version
python3 -m unittest discover -s tests -p test_browser_catalog.py -k test_shipped_catalogs_and_aliases -k test_single_and_album
```

Expect two tests to pass with zero skips. These tests compare the CLI JSON and
the validator's JavaScript in Node.js using the checkout's synthetic CSVs,
including the shared-UPC conflict and the single-and-album review. Use the
[browser steps above](#compare-with-the-browser) to test the live page.

## Record what you ran

The commands above install [0.3.0 from PyPI](https://pypi.org/project/music-catalog-toolkit/0.3.0/). A local build can report the same version. Include the installation source in your report. [Check the header and exit-code changes](upgrade.md).
For example, a synthetic CSV with `Track ISRC` and `Release UPC` reports
missing columns on the 0.2.1 wheel and passes on the 0.3.0 wheel.
[Try the sample](https://neurokai.github.io/music-catalog-toolkit/rules.html#release-upc-and-track-isrc).

- **Installed from PyPI:** in the sample folder, run the following with the
  same virtual environment as the checker and report the printed version.

  Linux and macOS:

  ```sh
  .venv/bin/python -I -c "from importlib.metadata import version; print(version('music-catalog-toolkit'))"
  ```

  Windows:

  ```powershell
  .\.venv\Scripts\python.exe -I -c "from importlib.metadata import version; print(version('music-catalog-toolkit'))"
  ```

- **Ran or built from a checkout:** from that checkout, report the output of
  `git rev-parse HEAD` and whether it had local changes.
- **Compared the engines in Node.js:** include the Node.js version, the
  checkout commit and the tests that ran.
- **Used the browser or Action:** report the page URL and test date, or the
  Action ref after `@` in the workflow. Include the synthetic example used.

## Instalar sem ativar o ambiente virtual

Salve o [exemplo de duas faixas](https://neurokai.github.io/catalog-checks/catalog.csv) como `catalog.csv` em uma pasta vazia.
Abra o terminal nessa pasta. Com Python 3.9 ou superior, execute apenas o bloco do seu sistema.
Os comandos usam o ambiente `.venv` diretamente, sem executar `Activate.ps1`.

**Linux e macOS**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install music-catalog-toolkit==0.3.0
.venv/bin/music-catalog-check catalog.csv --format json
```

**Windows (PowerShell ou cmd)**

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install music-catalog-toolkit==0.3.0
.\.venv\Scripts\music-catalog-check.exe catalog.csv --format json
```

O resultado esperado é `[]` (nenhum problema) e código de saída 0.
Para testar um conflito, troque apenas o segundo `demo-01` por `demo-02`,
salve o arquivo e repita o último comando. O mesmo UPC agora identifica
dois lançamentos distintos. Espere um erro e código de saída 1.

## Instalar sin activar el entorno virtual

Guarda el [ejemplo de dos pistas](https://neurokai.github.io/catalog-checks/catalog.csv) como `catalog.csv` en una carpeta vacía.
Abre la terminal en esa carpeta. Con Python 3.9 o posterior, ejecuta solo el bloque de tu sistema.
Los comandos usan el entorno `.venv` directamente, sin ejecutar `Activate.ps1`.

**Linux y macOS**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install music-catalog-toolkit==0.3.0
.venv/bin/music-catalog-check catalog.csv --format json
```

**Windows (PowerShell o cmd)**

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install music-catalog-toolkit==0.3.0
.\.venv\Scripts\music-catalog-check.exe catalog.csv --format json
```

El resultado esperado es `[]` (sin incidencias) y código de salida 0.
Para probar un conflicto, cambia solo el segundo `demo-01` por `demo-02`,
guarda el archivo y repite el último comando. El mismo UPC ahora identifica
dos lanzamientos distintos. Espera un error y código de salida 1.

## Reproduce the wheel verification

The [release workflow](https://github.com/NeuroKai/music-catalog-toolkit/actions/runs/52624950024) records the wheel digest. The [installation workflow](https://github.com/NeuroKai/music-catalog-toolkit/blob/main/.github/workflows/verify-package.yml) uses that digest and runs the installed executable outside the source tree. To reproduce it from this checkout in a separate environment:

```sh
python -m pip install --no-deps --only-binary=:all: --require-hashes -r verification/release.txt
python scripts/smoke_installed.py "$(command -v music-catalog-check)" --check-exports
```

Expect exit 0 and a line beginning with `Installed CLI:` and ending in
`passed`. On systems with `/usr/bin/false`, try this separate negative
control from a checkout of `main` to confirm the verifier still detects
failure with Python optimization enabled:

```sh
python -O scripts/smoke_installed.py /usr/bin/false
```

Expect exit 1 and `Installed CLI check failed: clean catalog`. This command
deliberately substitutes a failing executable for the installed checker.

<script>
(() => {
  const titles = {
    en: "Verify the published catalog checker | music-catalog-toolkit",
    pt: "Verificar o validador publicado | music-catalog-toolkit",
    es: "Verificar el validador publicado | music-catalog-toolkit"
  };
  const headings = {
    en: "Verify the published catalog checker",
    pt: "Verificar o validador publicado",
    es: "Verificar el validador publicado"
  };
  function languageForFragment(fragment) {
    if (fragment.startsWith("instalar-sem-") || fragment === "python-gerenciado-pelo-sistema") return "pt";
    if (fragment.startsWith("instalar-sin-") || fragment === "python-administrado-pelo-sistema") return "es";
    return "en";
  }
  function updateTitle() {
    const language = languageForFragment(location.hash.slice(1));
    document.title = titles[language];
    const heading = document.querySelector("h1");
    if (heading) heading.textContent = headings[language];
  }
  window.addEventListener("hashchange", updateTitle);
  updateTitle();
})();
</script>
