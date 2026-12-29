# Does your checker catch a barcode shared by two releases?

Use this synthetic file before relying on a check in CI. Two tracks share
a barcode, but their release titles differ and there is no release ID.

```csv
track title,release_title,isrc,barcode
"Sol, ao vivo",Luz,ZZAAA2600001,036000291452
Eco,Outro,ZZAAA2600003,036000291452
```

Paste it into the [web validator](https://neurokai.github.io/music-catalog-toolkit/#en)
and select **Validate**. For a command-line check, save it as UTF-8 in
`catalog.csv`. Use the environment where you installed the checker.

```sh
python -c "from importlib.metadata import version; print(version('music-catalog-toolkit'))"
music-catalog-check catalog.csv --format json
```

| Input | 0.2.1 package | 0.3.0 package |
| --- | --- | --- |
| As written | 1 review, exit 0 | 1 error, exit 1 |
| Rename only the header to `release title` | 1 error, exit 1 | 1 error, exit 1 |
| Start over and replace `Outro` with `Luz` | 1 review, exit 0 | No findings, exit 0 |

Exit 0 allows reviews. It does not confirm the identity of a release.
Exit 1 means at least one error. Exit 2 means the file could not be checked.
The web validator shows the findings. Exit codes apply to command-line runs.

## Migrate a workflow

1. Keep the original export private. Test the sample in a separate folder.
2. On 0.2.1 use `release title`, `title`, `isrc` and `upc`.
   On 0.3.0, use only one header per field. Aliases such as
   `Track ISRC` and `Release UPC` are accepted. Ambiguous columns fail validation.
3. When available, include a complete `release_id` column to distinguish
   releases that share a name. Keep identifiers as text to preserve zeros.
4. In a fresh virtual environment, install [0.3.0](https://pypi.org/project/music-catalog-toolkit/0.3.0/)
   with `python -m pip install music-catalog-toolkit==0.3.0`. Repeat the comparison
   and record the package version. For CI, [pin the Action](https://github.com/NeuroKai/music-catalog-toolkit#check-a-catalog-in-ci)
   to a reviewed commit. Installing the Python package does not update that pin.

[Report a result](https://github.com/NeuroKai/music-catalog-toolkit/issues/4)
with the commit or package version, example, expected result and actual result.
If your export uses different columns, share only fictional rows. Omit real paths,
titles, account names and identifiers.

## Português

Cole o exemplo acima no [validador](https://neurokai.github.io/music-catalog-toolkit/#pt).
O validador e o pacote 0.3.0 detectam um erro. Troque apenas `Outro` por `Luz` e valide de novo.
O erro deve desaparecer. Se usa o pacote 0.2.1, escreva `release title` com espaço
para que a verificação reconheça os dois lançamentos.

## Español

Pega el ejemplo en el [validador](https://neurokai.github.io/music-catalog-toolkit/#es).
El validador y el paquete 0.3.0 detectan un error. Cambia solo `Outro` por `Luz` y vuelve a validar.
El error debería desaparecer. En el paquete 0.2.1, usa `release title` con espacio
para identificar los dos lanzamientos.
