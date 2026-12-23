# Check a music catalog before a migration

[English](#english) · [Português](#português) · [Español](#español)

## English

1. Open the [validator](https://neurokai.github.io/music-catalog-toolkit/) with its synthetic catalog. You should see **three errors and one review**. One barcode has a wrong check digit. The last recording lacks both identifiers.
2. Look at the repeated ISRC. The two titles suggest different recordings. Check the source before assigning a new code. The same recording on two releases can legitimately use one ISRC.
3. Select **Clean example**. Both tracks share a release and its barcode. Expect zero findings. Try changing the second product ID to `demo-02` and validate again. Expect one conflicting-barcode error.

## Português

1. Abra o [validador](https://neurokai.github.io/music-catalog-toolkit/) com o catálogo fictício. São **três erros e um alerta para revisão**. Um código de barras tem o dígito verificador incorreto. A última faixa está sem os dois identificadores.
2. Confira o ISRC repetido. Os títulos sugerem gravações diferentes. Verifique a origem dos dados antes de atribuir outro código. A mesma gravação em dois lançamentos pode usar o mesmo ISRC.
3. Selecione **Clean example**. As duas faixas pertencem ao mesmo lançamento e compartilham o código de barras. O resultado deve ficar zerado. Altere o segundo identificador de produto para `demo-02` e clique em **Validate**. Agora o validador deve indicar um conflito de código de barras.

## Español

1. Abre el [validador](https://neurokai.github.io/music-catalog-toolkit/) con el catálogo ficticio. Verás **tres errores y un aviso para revisión**. Un código de barras tiene un dígito de control incorrecto. A la última pista le faltan los dos identificadores.
2. Revisa el ISRC repetido. Los títulos sugieren grabaciones diferentes. Comprueba el origen antes de asignar otro código. Una misma grabación en dos lanzamientos puede conservar su ISRC.
3. Selecciona **Clean example**. Ambas pistas pertenecen al mismo lanzamiento y comparten código de barras. El resultado debe quedar en cero. Cambia el segundo identificador de producto a `demo-02` y pulsa **Validate**. Deberías ver un conflicto de código de barras.

## Reproduce with the command line

From a checkout with the current code installed, run each command separately.

```sh
music-catalog-check examples/catalog-demo.csv --format json
music-catalog-check examples/catalog-demo-semicolon.csv --format json
```

The [first file](../examples/catalog-demo.csv) returns [four findings](../examples/catalog-demo.report.json) and exit code 1. The [second file](../examples/catalog-demo-semicolon.csv) uses alternate headers and quoted semicolons. It returns `[]` and exit code 0. See the [header table](rules.md#input).

[Share a reproducible result](https://github.com/NeuroKai/music-catalog-toolkit/issues/4) using the example name, version, environment, expected outcome and actual outcome. Only use synthetic data. Keep private reports and commercial identifiers off public issue trackers.
