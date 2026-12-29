# Check a music catalog before release or migration

[English](#english) · [Português](#português) · [Español](#español)

## English

Start with an export that has one row per track and columns for the track title, ISRC and release barcode (UPC or EAN). A playlist CSV may contain ISRCs without a barcode column. If you see **Missing required columns: upc**, export your catalog with release barcodes or request that export from your distributor. [Try the two-track catalog](https://neurokai.github.io/music-catalog-toolkit/?example=clean#en) to see the format and get zero findings.

1. Open the [validator](https://neurokai.github.io/music-catalog-toolkit/) with its synthetic catalog. You should see **three errors and one review**. One barcode has a wrong check digit. The last recording lacks both identifiers.
2. Look at the repeated ISRC. The two titles suggest different recordings. Check the source before assigning a new code. The same recording on two releases can legitimately use one ISRC.
3. [Can two tracks share a UPC?](https://neurokai.github.io/music-catalog-toolkit/?example=clean) Yes. Both tracks belong to the same release and have different ISRCs. Offline, select **Clean example**. Expect zero findings. Try changing the second product ID to `demo-02` and validate again. Expect one conflicting-barcode error.
4. [Can a single keep its ISRC on an album?](https://neurokai.github.io/music-catalog-toolkit/?example=single) Select **Single + album** offline. The same recording appears on two releases with different barcodes. Expect **0 errors and 1 review**. Confirm the audio matches. Now replace the second barcode with `036000291452` and validate. Sharing the barcode across these releases adds one error.

Export has both `title` (release) and `track_title` (recording)? Copy the file and rename only the headers to `release` and `title`, respectively, after verifying their meaning. [Try the before/after sample](rules.md#map-release-and-track-titles-before-validation) to see why the same barcode changes from review to error.

UPC in scientific notation? In **Clean example**, replace the first `036000291452` with `3.60E+10` and validate. Expect one error. Reimport barcodes as text from the original file. [Test your spreadsheet](https://neurokai.github.io/music-catalog-toolkit/roundtrip.html#en) with synthetic data.

[Install without activation](independent-verification.md#install-without-activation) with Python 3.9+. Save the two-track sample and run the three commands for your system. Expect `[]` and exit code 0.

If pip reports [`externally-managed-environment`](independent-verification.md#if-pip-reports-an-externally-managed-environment), use the Python executable inside `.venv` for the install step.

Choose **Download offline validator** to save a standalone HTML file. Open it locally without an internet connection. Only the built-in examples are saved with the page. JSON reports stay in English across languages.

## Português

Comece com um arquivo com uma faixa por linha e colunas para título da faixa, ISRC e código de barras do lançamento (UPC ou EAN). Um CSV de playlist pode trazer ISRC sem coluna de código de barras. Se aparecer **Faltam colunas obrigatórias: upc**, exporte o catálogo com os códigos de barras dos lançamentos ou peça essa exportação à distribuidora. [Teste o catálogo de duas faixas](https://neurokai.github.io/music-catalog-toolkit/?example=clean#pt) para conferir o formato. O resultado fica zerado.

1. Abra o [validador](https://neurokai.github.io/music-catalog-toolkit/#pt) com o catálogo fictício. São **três erros e um alerta para revisão**. Um código de barras tem o dígito verificador incorreto. A última faixa está sem os dois identificadores.
2. Confira o ISRC repetido. Os títulos sugerem gravações diferentes. Verifique a origem dos dados antes de atribuir outro código. A mesma gravação em dois lançamentos pode usar o mesmo ISRC.
3. [Duas faixas podem ter o mesmo UPC?](https://neurokai.github.io/music-catalog-toolkit/?example=clean#pt) Sim. As duas faixas pertencem ao mesmo lançamento e têm ISRCs diferentes. Se estiver offline, selecione **Exemplo válido**. O resultado deve ficar zerado. Altere o segundo identificador de produto para `demo-02` e clique em **Validar**. Agora o validador deve indicar um conflito de código de barras.
4. [O single mantém o ISRC quando entra no álbum?](https://neurokai.github.io/music-catalog-toolkit/?example=single#pt) Se estiver offline, selecione **Single + álbum**. A mesma gravação aparece em dois lançamentos com códigos de barras diferentes. Espere **0 erros e 1 revisão**. Confira se o áudio é o mesmo. Agora troque o segundo código de barras por `036000291452` e valide. Usar o mesmo código nos dois lançamentos acrescenta um erro.

O arquivo tem `title` (lançamento) e `track_title` (faixa)? Faça uma cópia, confirme o significado e renomeie somente os cabeçalhos para `release` e `title`, respectivamente. [Teste o exemplo antes e depois](rules.md#map-release-and-track-titles-before-validation) para ver por que o mesmo código de barras passa de revisão para erro.

UPC em notação científica? Em **Exemplo válido**, troque o primeiro `036000291452` por `3,60E+10` e valide. Espere um erro. Reimporte os códigos de barras do arquivo original como texto. [Teste sua planilha](https://neurokai.github.io/music-catalog-toolkit/roundtrip.html#pt) com dados sintéticos.

[Instale sem ativar o ambiente virtual](independent-verification.md#instalar-sem-ativar-o-ambiente-virtual) com Python 3.9 ou superior. Salve o exemplo de duas faixas e execute os três comandos do seu sistema. Espere `[]` e código de saída 0.

Se o pip mostrar [`externally-managed-environment`](independent-verification.md#python-gerenciado-pelo-sistema), use o executável do Python dentro de `.venv` para instalar.

Clique em **Baixar validador offline** e abra o arquivo HTML sem conexão. A página salva inclui apenas os exemplos fictícios. O relatório JSON continua em inglês.

## Español

Empieza con un archivo con una pista por fila y columnas para el título de la pista, el ISRC y el código de barras del lanzamiento (UPC o EAN). Una lista de reproducción puede exportarse con ISRC y sin una columna de códigos de barras. Si aparece **Faltan columnas obligatorias: upc**, exporta el catálogo con los códigos de barras de los lanzamientos o pídele ese archivo a tu distribuidora. [Prueba el catálogo de dos pistas](https://neurokai.github.io/music-catalog-toolkit/?example=clean#es) para ver el formato y obtener cero incidencias.

1. Abre el [validador](https://neurokai.github.io/music-catalog-toolkit/#es) con el catálogo ficticio. Verás **tres errores y un aviso para revisión**. Un código de barras tiene un dígito de control incorrecto. A la última pista le faltan los dos identificadores.
2. Revisa el ISRC repetido. Los títulos sugieren grabaciones diferentes. Comprueba el origen antes de asignar otro código. Una misma grabación en dos lanzamientos puede conservar su ISRC.
3. [¿Pueden dos pistas compartir el mismo UPC?](https://neurokai.github.io/music-catalog-toolkit/?example=clean#es) Sí. Ambas pistas pertenecen al mismo lanzamiento y tienen ISRC distintos. Sin conexión, selecciona **Ejemplo válido**. El resultado debe quedar en cero. Cambia el segundo identificador de producto a `demo-02` y pulsa **Validar**. Deberías ver un conflicto de código de barras.
4. [¿Conserva el sencillo su ISRC al incluirlo en un álbum?](https://neurokai.github.io/music-catalog-toolkit/?example=single#es) Sin conexión, selecciona **Sencillo + álbum**. La misma grabación aparece en dos lanzamientos con códigos de barras distintos. Verás **0 errores y 1 revisión**. Comprueba que el audio sea el mismo. Ahora cambia el segundo código de barras a `036000291452` y valida. Usar el mismo código en ambos lanzamientos añade un error.

¿El archivo tiene `title` (lanzamiento) y `track_title` (pista)? Haz una copia, confirma su significado y cambia solo los encabezados a `release` y `title`, respectivamente. [Prueba el ejemplo antes y después](rules.md#map-release-and-track-titles-before-validation) para ver por qué el mismo código de barras pasa de revisión a error.

¿UPC en notación científica? En **Ejemplo válido**, cambia el primer `036000291452` por `3,60E+10` y valida. Verás un error. Vuelve a importar los códigos de barras del archivo original como texto. [Prueba tu hoja de cálculo](https://neurokai.github.io/music-catalog-toolkit/roundtrip.html#es) con datos sintéticos.

[Instala sin activar el entorno virtual](independent-verification.md#instalar-sin-activar-el-entorno-virtual) con Python 3.9 o posterior. Guarda el ejemplo de dos pistas y ejecuta los tres comandos de tu sistema. El resultado debe ser `[]` y el código de salida 0.

Si pip muestra [`externally-managed-environment`](independent-verification.md#python-administrado-por-el-sistema), usa el ejecutable de Python dentro de `.venv` para instalar.

Pulsa **Descargar validador sin conexión** y abre el archivo HTML sin internet. La página guardada solo incluye los ejemplos ficticios. El informe JSON se mantiene en inglés.

## Reproduce with the command line

With [the checker installed](independent-verification.md#install-without-activation), save the three CSV files in one folder. Keep their names and run the commands below from that folder. These three examples give the same results on 0.2.1 and 0.3.0. [Other export headers can change the result](upgrade.md).

| Sample | Expected JSON | Exit |
| --- | --- | --- |
| [catalog-demo.csv](https://raw.githubusercontent.com/NeuroKai/music-catalog-toolkit/main/examples/catalog-demo.csv) | [Three errors and one review](https://raw.githubusercontent.com/NeuroKai/music-catalog-toolkit/main/examples/catalog-demo.report.json) | 1 |
| [catalog-demo-semicolon.csv](https://raw.githubusercontent.com/NeuroKai/music-catalog-toolkit/main/examples/catalog-demo-semicolon.csv) | `[]` with alternate headers and quoted semicolons | 0 |
| [single-album.csv](https://raw.githubusercontent.com/NeuroKai/music-catalog-toolkit/main/examples/single-album.csv) | One ISRC review | 0 |

Run each command separately. If you installed without activation, use the executable path from the installation guide in place of `music-catalog-check`.

```sh
music-catalog-check catalog-demo.csv --format json
music-catalog-check catalog-demo-semicolon.csv --format json
music-catalog-check single-album.csv --format json
```

For a source checkout, run these commands in the `examples` folder. See the [header table](rules.md#input).

[Share a reproducible result](https://github.com/NeuroKai/music-catalog-toolkit/issues/4) using the example name, version, environment, expected outcome and actual outcome. Only use synthetic data. Keep private reports and commercial identifiers off public issue trackers.
