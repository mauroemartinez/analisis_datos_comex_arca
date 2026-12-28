# Argentine Import Data Toolkit (ARCA)

<p>
  <a href="README.md"><img src="https://raw.githubusercontent.com/mauroemartinez/mauroemartinez/main/assets/lang/en-active.svg" alt="English" height="30"></a>
  <a href="README.es.md"><img src="https://raw.githubusercontent.com/mauroemartinez/mauroemartinez/main/assets/lang/es.svg" alt="Leer en español" height="30"></a>
</p>

Python tools to download, convert, query and filter the public Argentine international trade data published by ARCA.

## In short

👉 **Try it:** [mauroemartinez.github.io/analisis_datos_comex_arca/?demo=1](https://mauroemartinez.github.io/analisis_datos_comex_arca/?demo=1). It is a free GitHub page, with no server, and a small sample already loaded: rubber and nitrile gloves from January 2024 onward (under 300 KB).

With this repository you can:

1. **Download ARCA's official import data, for free**, for the range of months you choose.
2. **Turn it into compressed Parquet and merge it into a single history**, as small as possible (2018 to today, about 2 GB), queried in seconds with DuckDB or Polars.
3. **Explore it on the same page as the link above, but with your data and on your computer:** open the files you downloaded and filter by importer, NCM code, country, customs office and dates, with charts and CSV export. Nothing is uploaded anywhere.
4. **Query it with Python or SQL** and export it to Excel.
5. **See it as a dashboard, three times:** the same five pages of Argentina's imports built in Tableau ([live](https://public.tableau.com/app/profile/mauro.martinez2385/viz/importaciones_argentina/Panorama)), in Power BI and as a Streamlit app ([live](https://importaciones-argentina-globalaize.streamlit.app/)), all from code and compared [below](#the-same-dashboard-in-tableau-power-bi-and-streamlit).

Step by step, with screenshots: [docs/TUTORIAL.en.md](docs/TUTORIAL.en.md).

Official source: ARCA's Información Agregada de Comercio Exterior (aggregated international trade data, in Spanish).

https://arca.gob.ar/operadoresComercioExterior/informacionAgregada/informacion-agregada.asp

This repository is ready to be published: it does not include monthly databases, generated outputs or real commercial lists of NCM tariff codes. The notebooks in `notebooks/` are versioned (on purpose): they are usage tutorials, reviewed and without outputs, not explorations with proprietary data.

## Stack

Python with DuckDB, Polars, pandas and PyArrow over Parquet (zstd); Jupyter notebooks with Matplotlib; the web explorer is a single static page with DuckDB-WASM and hand-drawn SVG charts, published on GitHub Pages by a GitHub Actions workflow (`.github/workflows/pages.yml`). The dashboards come from Python: the Tableau workbook as XML over a Hyper extract, the Power BI project as TMDL and JSON, and a Streamlit app with DuckDB and Plotly.

## What it is for

- Downloading and keeping up to date **a single** `Data/impo_historico.parquet` with all of ARCA's monthly imports (`--actualizar`, see below).
- Querying that history by importer, NCM code, general summary or free-form SQL.
- Generating a final monthly table with one row per item.
- Filtering NCM codes from an editable local list.
- Exploring it through tutorials (`notebooks/`) or a backend-free web explorer (`explorer/`), which you can [try online with sample data](https://mauroemartinez.github.io/analisis_datos_comex_arca/?demo=1). A [step-by-step tutorial](docs/TUTORIAL.en.md) shows how.

## The same dashboard in Tableau, Power BI and Streamlit

Argentina's imports from 2019 to 2026, built three times: in Tableau, in Power BI and as a Streamlit app. Same data (one DuckDB summary), same five pages, same GlobalAIze look and the same figures. All three come from code, so what changes from one to the other is the tool, not the analysis.

<table>
  <tr>
    <th width="50%"><img src="https://img.icons8.com/color/48/power-bi.png" width="26" alt="" align="absmiddle"> Power BI</th>
    <th width="50%"><img src="https://img.icons8.com/color/48/tableau-software.png" width="26" alt="" align="absmiddle"> Tableau</th>
  </tr>
  <tr>
    <td><img src="assets/tres-tableros/power-bi-importaciones.gif" alt="The Power BI report, page by page"></td>
    <td><img src="assets/tres-tableros/tableau-importaciones.gif" alt="The Tableau dashboard, page by page"></td>
  </tr>
  <tr>
    <td>Project in <a href="powerbi/"><code>powerbi/</code></a>: open <code>Importaciones_Argentina.pbip</code> with Power BI Desktop.</td>
    <td><a href="https://public.tableau.com/app/profile/mauro.martinez2385/viz/importaciones_argentina/Panorama">Live on Tableau Public</a>. Code in <a href="tableau/"><code>tableau/</code></a>.</td>
  </tr>
</table>

<table>
  <tr>
    <th><img src="https://img.icons8.com/color/48/streamlit.png" width="26" alt="" align="absmiddle"> Streamlit</th>
  </tr>
  <tr>
    <td><img src="assets/tres-tableros/streamlit-importaciones.gif" alt="The Streamlit app, page by page"></td>
  </tr>
  <tr>
    <td><a href="https://importaciones-argentina-globalaize.streamlit.app/">Live on Streamlit Community Cloud</a>, in English and Spanish, dark and light. Code in <a href="streamlit_app/"><code>streamlit_app/</code></a>.</td>
  </tr>
</table>

Each GIF follows the same path: the overview, a click on Brazil (the whole page becomes Brazil), origins, products, logistics and method. The Power BI report is not published online: sharing one privately needs a paid license, and Publish to web has to be enabled by an administrator. It lives here as a project that anyone can open. The Streamlit app sleeps when nobody uses it and takes a few seconds to wake up.

### From about 710 GiB of text to a 5 MB file

| Step | What it is | Rows | Size |
|---|---|---:|---:|
| ARCA's monthly `.lst` files | Raw text, one row per tariff concept | | about 710 GiB ([estimated](#how-much-space-parquet-saves-compared-with-the-raw-lst)) |
| `Data/impo_historico.parquet` | The same rows as sorted, zstd-compressed Parquet | 683.9 million | 2.17 GiB |
| `tableau/importaciones_argentina.parquet` | DuckDB summary from 2019: one row per month, HS chapter, origin and transport mode | 539,822 | 5.1 MB |
| `streamlit_app/datos/importaciones.parquet` | The same summary with only the columns the app queries. It is in the repo, so the app runs from a clone | 538,026 | 3.6 MB |
| The dashboards themselves | The Tableau workbook (XML), the Power BI project (TMDL and JSON) and the Streamlit app (Python) | | 169 KB, 678 KB (348 KB of that is the color theme) and 98 KB of text |

DuckDB does the middle step in under two minutes on a laptop, with no database server. It reads 655 million rows (2019 onward), keeps one row per item (the FOB value repeats on every tariff concept of an item, so adding up rows would count it several times) and groups 43 million items into the summary. Parquet is why the files are this small: it is columnar, typed and compressed, so Power BI reads dates and numbers as they are, with no separators or decimal marks to guess, and the Streamlit app loads the whole table in memory in a fraction of a second. Tableau gets the same summary as a Hyper extract (10.7 MB), which is what Tableau Public requires. As CSV it would weigh 74 MB.

Electricity (HS 2716) is left out: its declarations add about USD 40 billion with items repeated beyond what the interconnection can carry, which doubled the weight of fuels. All three dashboards have a Method page that shows it.

### Same panel, three ways

| Panel | Tableau | Power BI | Streamlit |
|---|---|---|---|
| Cards | Text sheets. "Top origin" and "top product" are nested `FIXED` expressions that return a single mark | Card visuals over DAX measures (`TOPN`). The card centers its value, so its labels are centered too | HTML tiles filled from the same queries as the rankings. With a filter on, the tile shows the selected origin and its share |
| Monthly evolution | Dual axis: an area for the month, a line for a `WINDOW_AVG` table calculation, and reference lines for four policy changes | One area chart with two series (the shade is turned off for the moving average, a `DATESINPERIOD` measure) and constant lines on the X axis | One query with a window function (`avg(...) OVER (ORDER BY fecha ROWS BETWEEN 11 PRECEDING AND CURRENT ROW)`), drawn with Plotly |
| Rankings | Bars with a top-N filter | Bars with a `RANKX` measure. The end of the axis is another measure, so the label always fits outside the bar | `ORDER BY ... DESC` and the first rows. The label is written in the right margin, so it fits on a wide screen and on a phone |
| A click filters the page | One filter action per source sheet, listing its target sheets | Native: one report setting makes a click filter the other visuals instead of highlighting them | A click on a bar or on the map sets one of two filters that sit above every page and travel in the URL |
| After the click | Top-N filters are computed before the action: the list shows the overall top 7, filtered, and the "top product" card cannot follow | Measures are computed again in the new context: the top 7 is re-ranked and the card shows the top product of the selection | Every query takes the same `WHERE`, except the one that compares that dimension: it keeps all its rows and highlights the selection |
| Map | Filled map with the base layers off: only the countries, over the glass panel | Bing filled map on its dark canvas, colored by conditional formatting | Plotly choropleth by ISO code, with no base layers |
| Lines by partner | A label on the last year only, from a calculated field | The same, with a measure that is blank except in the last year, used as a custom label | A dot and a label on the last year of each line |
| Evolution of one origin or product group | A panel that shows the item clicked on the map or on the treemap | The same, through cross-filtering | Small multiples: the top six side by side, each with its own scale, and the selected one highlighted |
| Treemap | Product group, then chapter, with white labels | By chapter. Power BI writes the labels inside a treemap in the theme's background color, so the gradient uses lighter tones | Product group, then chapter, in one tone (size already says how much). A click zooms into a group |
| Heat matrices | Square marks with a continuous palette | Matrix visuals with a background color scale | Plotly heatmaps. The number in each cell is white or near black, whichever reads better on that cell |
| Biggest changes | The 11 chapters above USD 1 billion | The 7 that changed the most: bars in Power BI do not go below about 20 pixels per category | The 11 largest chapters of the selection (with no filter, the same 11) |
| Share of each mode by year | Stacked bars with a share computed by a `FIXED` expression | 100% stacked columns: the visual computes the share, with no measure | Stacked columns from `sum(...) OVER (PARTITION BY year)`. The percentage goes inside only where it fits |
| Electricity against fuels | Synchronized dual axis | Combo chart with the secondary axis turned off, so both series share the scale | Columns and a line on one axis. The line is labeled only where it is above the columns |

### What changes when you work with each one

- **Where the logic lives.** In Power BI it lives in the model: a star schema (facts, calendar, origin, product and transport mode) with 57 DAX measures that every visual reuses. In Tableau it is one flat extract and 31 calculated fields, closer to each sheet. In Streamlit it is SQL: 14 queries in one module, run by DuckDB over one in-memory table, and the app shows each query next to its chart (the "SQL and data" button).
- **Time windows.** In Power BI "the last 12 months" is a measure over a calendar table, anchored to the last month with data. In Tableau the two 12-month windows come already computed as columns of the summary, which keeps the LOD expressions simple. In Streamlit two boolean columns are added when the table is loaded, and the queries filter on them.
- **Order of operations.** Tableau has a fixed pipeline (context filters, `FIXED`, top-N and dimension filters, table calculations), and a design has to respect it. DAX evaluates each measure in the filter context of its cell, so a click changes everything by default and you write `REMOVEFILTERS` where you do not want it to. In SQL nothing is implicit: each query says in its `WHERE` what it is filtered by.
- **Layout and look.** Tableau and Power BI reach the glass design the same way: one background image per page with the panels, titles and brand fonts, and transparent visuals on top. In Power BI a JSON theme styles every visual at once; in Tableau each sheet is formatted on its own, and Tableau Public draws text slightly larger than Desktop, so text needs room. Streamlit has no canvas: the layout is columns that reflow on a phone, the glass is CSS, and adding a second language and a light theme was a matter of two dictionaries.
- **As code.** Power BI's PBIP format (TMDL and PBIR) is documented. Tableau's `.twb` is XML with no public documentation. In both cases the list of valid properties was read from the installation itself (Tableau's XML schema, Power BI's theme schema) instead of guessed. The Streamlit app is plain Python, about 1,500 lines in six modules.
- **Checking the numbers.** Power BI's local model answers DAX queries from outside, so its figures were compared with DuckDB one by one. Tableau Public Desktop has no such door: each page was captured and read. The Streamlit app has 63 tests: they run every page in both languages and compare its SQL with pandas and with the reference figures.
- **Publishing.** Tableau Public is free, but everything on it is public, and the data can be downloaded unless the author turns that off. In Power BI, sharing a report privately needs a paid license, and Publish to web makes it visible to anyone and has to be enabled by an administrator. Streamlit Community Cloud is free for a public repo, and the data file has to be in that repo: that is why the app reads an aggregate and not the full history.

### The numbers are the same

`python tableau/cifras_de_referencia.py` computes the key figures again, in SQL with DuckDB. The three dashboards show them: USD 63.4 billion imported in the last 12 months (1.9% less than the 12 before), China as the first origin with 25.3% (5.9 points more than in 2019), 48.3% arriving by sea. After a click on Brazil (the Streamlit tests check these): USD 13.5 billion (14.3% less), 40.9% of it vehicles and 56.0% by truck.

### Rebuilding them

```bash
pip install -r tableau/requirements.txt
python tableau/preparar_datos.py         # DuckDB summary as CSV, Hyper and Parquet (needs Data/impo_historico.parquet)
python tableau/fondos.py                 # page backgrounds (needs IBM Plex Sans and Newsreader, from Google Fonts, in tableau/marca/fuentes/)
python tableau/generar_twb.py            # tableau/importaciones_argentina.twb, for Tableau Public Desktop
python powerbi/generar_pbip.py           # powerbi/Importaciones_Argentina.pbip, for Power BI Desktop
python streamlit_app/exportar_datos.py   # the table the Streamlit app reads
```

The Streamlit app runs from a fresh clone, because its data file is in the repo:

```bash
pip install -r streamlit_app/requirements.txt
streamlit run streamlit_app/app.py
pip install pytest && python -m pytest streamlit_app/tests -q
```

`tableau/diseno.py` is the single source of truth for positions, colors and texts of the Tableau workbook and the Power BI report: both generators read it, which is why the panels land in the same place. A test checks that the Streamlit app uses the same colors. The Power BI generator writes the folder of the summary into the model's `CarpetaDatos` parameter, so run it on your machine and press Refresh the first time you open the project.

<sub>Icons by <a href="https://icons8.com">Icons8</a>. Power BI, Tableau and Streamlit are trademarks of their owners.</sub>

## Structure

```text
.
|-- assets/                           (screenshots used in this README)
|-- Data/
|   |-- descargar_historico_impo.py   (downloads + consolidates the single history file)
|   |-- consultar_impo.py             (quick queries by importer/NCM/SQL)
|   |-- consultar_impo_polars.py      (same summary, polars reference)
|   |-- tabla_final.py                (one-row-per-item table, one period)
|   |-- _fuente_impo.py               (resolves history vs. standalone monthly file)
|   `-- impo_historico.parquet and other local data, not versioned
|-- codigos/
|   `-- codigos_arca.py               (ARCA/AFIP code dictionaries)
|-- notebooks/
|   |-- 01_introduccion.ipynb         (basic: loading, dates, filters)
|   |-- 02_analisis_intermedio.ipynb  (time series, countries, NCM)
|   `-- 03_avanzado.ipynb             (performance, bounded memory, outliers)
|-- explorer/
|   |-- index.html                    (dashboard with filters and charts, DuckDB-WASM, no backend)
|   |-- dividir_para_navegador.py     (splits impo_historico.parquet into one .parquet per year)
|   `-- data/                         (output of dividir_para_navegador.py, not versioned)
|-- docs/
|   `-- EXPLORACION_ONLINE.md         (online/self-hosted exploration architecture, in Spanish)
|-- exports/
|   `-- local working folder, not versioned (see below)
|-- tableau/
|   |-- preparar_datos.py              (DuckDB summary: CSV, Hyper extract and Parquet)
|   |-- diseno.py, fondos.py           (layout, texts and page backgrounds, shared with Power BI)
|   |-- generar_twb.py                 (writes the Tableau workbook)
|   |-- cifras_de_referencia.py        (the key figures again, in SQL, to check the three dashboards)
|   `-- importaciones_argentina.twb    (the generated workbook)
|-- powerbi/
|   |-- generar_pbip.py                (writes the model, the measures and the pages)
|   `-- Importaciones_Argentina.pbip   (the generated project, with its SemanticModel and Report folders)
|-- streamlit_app/
|   |-- app.py                         (the app: header, filters and five pages)
|   |-- consultas.py                   (one SQL query per panel, run by DuckDB)
|   |-- graficos.py, estilo.py         (Plotly charts and the brand's CSS, dark and light)
|   |-- textos.py                      (Spanish and English)
|   |-- exportar_datos.py              (writes datos/importaciones.parquet from the summary)
|   `-- tests/                         (every page in both languages, and the figures against pandas)
|-- filtrar_posiciones.py
|-- posiciones_interes.ejemplo.txt
|-- requirements.txt
|-- README.md                         (this file, in English)
`-- README.es.md                      (in Spanish)
```

Data and outputs are ignored by Git: `.csv`, `.xlsx`, `.parquet`, `.lst`, `.zip`, local databases and generated exports. `*.ipynb` is ignored except for what is in `notebooks/`.

## Installation

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Downloading and converting imports

The end product of this pipeline is **a single file**: `Data/impo_historico.parquet`, with all months already merged. Everything else (ZIP, LST, monthly Parquet) is an intermediate working file, and it is deleted automatically as soon as it has been added to the history.

### One command for everything: `--actualizar`

Whether it is the first time (`impo_historico.parquet` does not exist yet) or
you already have a history and want to bring in the new months published since
the last run, the command is always the same:

```powershell
python Data\descargar_historico_impo.py --actualizar
```

- **If `impo_historico.parquet` does not exist**: it does a full load of the
  whole range ARCA has published (it can take hours and use a lot of temporary
  disk space for the final `ORDER BY`, although it frees that space on its own
  when it finishes; see "Running on a machine with 4 GB of RAM" below for what
  that means on a small machine).
- **If it already exists**: it checks the last loaded period, downloads and
  converts only what is new, and appends it **without re-sorting the hundreds
  of millions of existing rows** (see "Why DuckDB and why Parquet" below for
  the details of how). This is the intended way to run it every so often.
- If ARCA has not published anything new yet, it finishes right away without
  touching the file. Running it more often than needed does not break anything.

Other flags, for specific cases (most of the time `--actualizar` alone is enough):

- `--desde`/`--hasta YYYYMM`, `--mes YYYYMM` (repeatable): to limit the run to a range or to specific months instead of everything published.
- `--sin-descarga --force`: downloads nothing, only rebuilds the history from the `impo_YYYYMM.parquet` files already in `Data/` (re-sorts everything; meant for repairing the history, not for routine updates).
- `--keep-mensuales`: keeps each month's `impo_YYYYMM.parquet` after merging them (by default they are deleted, to avoid doubling the disk space used).
- `--solo-listar`: lists the periods ARCA has published and exits, without downloading anything.

Not every month has the item/importer-level detailed file this pipeline uses: **February to July and September 2018** are only published in an "aggregated" version (no importer name and no item detail, only totals by NCM code and country, with completely different columns). The script detects them on its own and skips them with a warning, without breaking; they remain a known gap in the history.

### The single history file

`Data/impo_historico.parquet` has one row per (declaration, item, tariff concept), the same as the monthly Parquet files, plus a `PERIODO` column (`YYYYMM`, text) that identifies the source month:

| Column | Type | Notes |
|---|---|---|
| `PERIODO` | text `YYYYMM` | Only in the consolidated history, not in standalone monthly Parquet files. |
| `ADU` | text | Customs office code (see `codigos/codigos_arca.py:ADUANAS`). |
| `DESTINACION` | text | Declaration/customs entry number. |
| `NUM_ITEM` | integer | Item within the declaration. |
| `FECHA` | text `YYYYMM` | Same as `PERIODO`, exactly as it comes in the `.lst`. |
| `NOMBRE_IMPORTADOR` | text | Company name. |
| `MEDIO_TRANSPORTE` | text | Code (see `codigos_arca.py:MEDIOS_TRANSPORTE`). |
| `UNIDAD_MEDIDA` | text | Code (see `codigos_arca.py:UNIDADES`). |
| `CANT_UNIDAD_MEDIDA` | double | Quantity in that unit. |
| `FOB_UNITARIO_USD` | double | Item FOB; repeated on every tax line of the same item. |
| `FOB_TOTAL_USD` | double | Total FOB of the declaration; repeated on all of its items. |
| `DIVISA` | text | Currency of the transaction. |
| `PAIS_ORIGEN` / `PAIS_PROCEDENCIA` | text | Country code (see `codigos_arca.py:PAISES`). |
| `POS_NCM` | text | Tariff code. |
| `ARANCEL_CONCEPTO` | text | Type of tax or duty on this line. |
| `ARANCEL_MONTO` | double | Amount of that tax or duty. |

`FECHA`/`PERIODO` are `YYYYMM` text, not an actual date. To convert them to `DATE` (so you can filter by range, group by year, etc.):

```sql
-- DuckDB / SQL: first day of the month
strptime(PERIODO || '01', '%Y%m%d')::DATE

-- Filter a date range
SELECT * FROM read_parquet('Data/impo_historico.parquet')
WHERE PERIODO BETWEEN '202301' AND '202312';   -- all of 2023, YYYYMM text comparison

-- Group by year (the first 4 characters of PERIODO)
SELECT substr(PERIODO, 1, 4) AS anio, sum(FOB_TOTAL_USD) FOB
FROM read_parquet('Data/impo_historico.parquet')
GROUP BY 1 ORDER BY 1;
```

```python
# pandas
import pandas as pd
df = pd.read_parquet("Data/impo_historico.parquet", columns=["PERIODO", "POS_NCM", "FOB_TOTAL_USD"])
df["fecha"] = pd.to_datetime(df["PERIODO"], format="%Y%m")
```

```python
# polars (lazy: does not load everything into RAM, only the columns it uses)
import polars as pl
q = (
    pl.scan_parquet("Data/impo_historico.parquet")
    .with_columns(pl.col("PERIODO").str.strptime(pl.Date, "%Y%m").alias("fecha"))
    .filter(pl.col("fecha").is_between(pl.date(2023, 1, 1), pl.date(2023, 12, 31)))
)
```

See `notebooks/` (in Spanish) for complete tutorials, from basic to advanced, with these and other examples.

### Why DuckDB and why Parquet

Two different tools, for two different jobs:

- **DuckDB** is the *compute* engine: it parses the `.lst` (text separated by `'`, with type sniffing that tolerates broken columns, literal quotes and report footers, see below), runs the `ORDER BY` of the consolidation, and answers ad hoc SQL queries (`consultar_impo.py`) without needing a database server or loading everything into RAM. It is the piece that makes it possible to process files of several GB on a machine with 4 GB of RAM (see "Running on a machine with 4 GB of RAM" below).
- **Parquet** is the *storage* format: columnar and compressed (zstd), it lets you read only the columns you need (column pruning) and skip entire row groups by value range (predicate pushdown), instead of reading the whole file for every query. It is also the format that DuckDB, pandas, polars and practically any modern analysis tool read without friction, so it works as a stable interface between this pipeline and whatever anyone wants to do with the data afterwards.

One detail worth pointing out: the consolidated history (`agregar_al_historico`/`combinar_historico`) avoids re-sorting the hundreds of millions of existing rows on every update. Since new months always come after everything already in the history, it is enough to sort each new month on its own (small, it fits comfortably in memory) and append it after the existing history: `PERIODO` is already increasing across files, so the result stays correctly sorted without a full `ORDER BY` over the whole dataset. That is what makes it viable to run `--actualizar` often, instead of re-sorting everything every time (which is precisely the step that uses the most RAM and temporary disk, see the 4 GB of RAM section).

### How much space Parquet saves compared with the raw `.lst`

The pipeline deletes each month's `.lst` as soon as it converts it (they are uncompressed plain text, several GB each), so they are not all kept around to measure the exact total. This is an estimate based on a sample of 7 months for which the real size of the `.lst` inside the ZIP could be measured (without decompressing it, by reading the ZIP metadata) against the size of the resulting monthly Parquet:

| Period | Uncompressed `.lst` | Monthly Parquet | Ratio |
|---|---:|---:|---:|
| 2018-10 | 3.75 GiB | 55.6 MiB | 69x |
| 2018-11 | 3.18 GiB | 46.7 MiB | 68x |
| 2018-12 | 2.73 GiB | 40.6 MiB | 67x |
| 2021-05 | 4.70 GiB | 95.2 MiB | 51x |
| 2022-11 | 5.30 GiB | 20.8 MiB | 261x |
| 2023-08 | 6.84 GiB | 31.8 MiB | 220x |
| 2025-10 | 6.46 GiB | 45.3 MiB | 146x |

The ratio varies a lot from month to month (51x to 261x) depending on how repetitive that month's values are (more distinct importers/NCM codes compress worse). Taking the size-weighted ratio of this sample (≈100x) and applying it to the 88 months with transaction-level detail that were loaded at the time of measuring (6.36 GiB in monthly Parquet, before merging them):

- **Estimated raw `.lst` (88 months)**: between ~320 GiB (most compressible end) and ~1.66 TiB (least compressible end), with **~640 GiB** as the central estimate.
- **Actual `impo_historico.parquet` (those same 88 months)**: **2.01 GiB** (616 million rows, 2018-01 to 2025-11).
- **Reduction**: between ~160x and ~825x depending on the end, **~320x** in the central case.

The consolidated history also weighs considerably less than the simple sum of its monthly Parquet files (2.01 GiB versus 6.36 GiB for those 88 months, ~3x less): with everything sorted by `POS_NCM`/`DESTINACION`/item in a single file, zstd finds many more consecutive repeated values than in 88 small files, each sorted separately. This is not just tidiness: it is the main reason why "a single history file" is smaller than "N files with the same data".

(This does not count the 7 months of 2018 that only have an aggregated report: they are a different, much smaller format, and would not be comparable.)

**Current status** (after running `--actualizar` for the first time with this version): `impo_historico.parquet` has **683,858,821 rows, 97 months, 2018-01 to 2026-08**, in **2.17 GiB**. Scaling the estimate above in proportion to the growth in rows (683,858,821 / 616,041,305 ≈ 1.11x), the equivalent raw `.lst` would be around **~710 GiB** (range ~355 GiB to ~1.8 TiB), that is, practically the same order of magnitude of reduction (~325x in the central case). This figure will be re-run, not recalculated by hand, on each future update: there is no need to keep it in sync by hand, it is just a snapshot of this moment.

### Running on a machine with 4 GB of RAM

This downloader was tested by downloading the full history (more than 100 months, some with `.lst` files of several GB of plain text) on a laptop with **4 GB of RAM in total**, often with less than 1 GB free because Chrome, VS Code and other apps were open. That brought to light several problems that a single test month does not show:

- **Items with no associated tax**: the amount field is filled with spaces instead of being empty, and DuckDB could not type the column directly from the CSV. Everything is read as `VARCHAR` and cast with `TRY_CAST(NULLIF(TRIM(...), ''), tipo)`.
- **Report footer at the end of each `.lst`**: blank lines plus a `"N rows selected."` after the last real row, which broke the expected column count. It is filtered out by checking that `FECHA` has a period format (`^[0-9]{6}$`).
- **Literal quotes in some company names**: one company has a `"` as part of its name, and DuckDB took it as a quote delimiter instead of plain text. The file is read with `quotechar=""` so that no quote character is interpreted as one.
- **No RAM headroom for months of several GB**: with a low `PRAGMA memory_limit` (set by hand according to the free RAM at the time, between 400 MB and 1 GB) and `threads=1`, DuckDB spills to disk instead of trying to use all the available RAM. And most importantly: **each month is converted in a separate Python process** (`--convertir-uno PERIODO`, via `subprocess.run`), so the operating system frees all that memory when that particular month finishes, instead of relying on the runtime to free it between iterations of a single long-running process.

If you run this on an even smaller machine, lower `memory_limit` further in `Data/descargar_historico_impo.py` (look for `PRAGMA memory_limit`).

## Notebooks

`notebooks/` has three tutorials (in Spanish), from basic to advanced, meant to be read in order:

1. **`01_introduccion.ipynb`**: loading the history, available columns, `YYYYMM` → `DATE` dates, basic filters and aggregates.
2. **`02_analisis_intermedio.ipynb`**: time series, year-over-year change, decoding countries/customs offices with `codigos_arca.py`, rankings by NCM code and importer.
3. **`03_avanzado.ipynb`**: why the order of the file makes filtering by date cheap, lazy `polars`, processing in chunks with little RAM, price outlier detection, exporting large subsets.

They are versioned without outputs (run them and save them clean if you edit them). They require `jupyterlab`, `matplotlib` and `polars` from `requirements.txt`:

```powershell
jupyter lab notebooks
```

## Exploring the dataset online or self-hosted (or from a USB drive)

> **Try it online, nothing to install:** [https://mauroemartinez.github.io/analisis_datos_comex_arca/?demo=1](https://mauroemartinez.github.io/analisis_datos_comex_arca/?demo=1) opens the explorer with a sample already loaded: rubber and nitrile gloves (NCM 4015), January 2024 onward, only importers that are companies (individuals are left out), under 300 KB. The same page also opens your own local Parquet files, which never leave your computer.
>
> **Step-by-step tutorial, with screenshots:** [docs/TUTORIAL.en.md](docs/TUTORIAL.en.md): the online explorer, the explorer with the full history, and queries with Python and SQL (including why you must collapse to one row per item before adding up FOB).
>
> **How it is published:** a GitHub Action (`.github/workflows/pages.yml`) copies `explorer/index.html` and the sample in `explorer/demo/` to GitHub Pages on every push that touches them. The sample is rebuilt with `python explorer/armar_demo.py Data/impo_historico.parquet explorer/demo/guantes-4015.parquet`. The full history is not published (see below).

`explorer/index.html` is a static page, with no backend, that runs **DuckDB directly in the browser** (via DuckDB-WASM) against `impo_historico.parquet`, with filters (importer, NCM code, country, customs office, customs regime type, date range), charts (monthly/quarterly/yearly/year-over-year evolution, top 15 importers, top 15 NCM codes) and an indicator of change against the previous period. No SQL box is required: the filters build the queries on their own (although there is still an "Avanzado" (Advanced) section with free-form SQL for anyone who wants it).

Filters, with several years loaded at once and multiple selection for customs office / customs regime type:

<p align="center"><img src="docs/img/tutorial-1-inicio.jpg" alt="Explorer filters with several years loaded and customs regime types selected" width="700" /></p>

Metric cards (importers, items, customs entries, FOB, change) and the evolution chart:

<p align="center"><img src="docs/img/tutorial-2-tarjetas-y-mensual.jpg" alt="Metric cards and monthly evolution chart" width="700" /></p>

Top 15 importers and top 15 NCM codes by FOB:

<p align="center"><img src="docs/img/tutorial-4-rankings-y-resultados.jpg" alt="Bar charts of the top 15 importers and the top 15 NCM codes" width="700" /></p>

Results table, with the SQL query built by the filters (editable) and "Exportar CSV" (Export CSV):

<p align="center"><img src="docs/img/tutorial-5-resumen-y-sql.jpg" alt="Results table and auto-generated SQL query" width="700" /></p>

Two ways to use it, without writing any code:

- **Local, with no internet needed for the data** (designed to be carried on a USB drive): you pick the Parquet file with the page's file selector; it is never uploaded anywhere, and all the computing happens in your browser. It only needs internet once, to fetch DuckDB-WASM.
- **With a remote URL**: if the Parquet file is published on an object storage service that supports Range requests, the page requests over HTTP only the row groups each query needs (it takes advantage of the same sort by `PERIODO` that already makes date filters cheap in native DuckDB).

### Splitting the history into one file per year, for local use

`impo_historico.parquet` already weighs more than 2 GiB, which is the limit Chrome (and the other Chromium-based browsers) has for loading a file into memory in one go. To keep using the local explorer with the full history, you first have to split it:

```powershell
python explorer\dividir_para_navegador.py
```

This generates `explorer/data/impo_YYYY.parquet`, one file per year (measured on the real history: 2018 weighs ~104 MiB, and the heaviest year so far, 2024, ~314 MiB, all well below the browser limit). It is best to run it after each `--actualizar`, so the current year stays up to date.

In the file selector of `explorer/index.html` you can pick **several years at once**: the explorer combines them with DuckDB's `read_parquet([...])` and treats them as a single table, without the user having to do anything special. Practical recommendation: do not load more than ~2 GiB in total at once in the browser (that is, not all 9 years together): it is not only the limit for an individual file, but the total memory the browser has to hold for that tab. For analyses that need to combine the entire history at once, use the notebooks or `consultar_impo.py`/`tabla_final.py` locally: there the limit is the machine's RAM, not a fixed browser ceiling, and they are already designed to run with little RAM (see "Running on a machine with 4 GB of RAM" above).

Why the split or full file is not published in this GitHub repository: even split by year, each file weighs between ~100 and ~330 MiB, above the 100 MB per-file limit that Git applies without extensions (Git LFS or GitHub Releases allow it, but they add a quota or cost and one more piece to keep in sync on every monthly update, with no real need). That is why this repository publishes the *code* that generates the data, not the data itself: anyone can rebuild exactly the same `impo_historico.parquet` by running `python Data\descargar_historico_impo.py --actualizar`, and then split it locally with `dividir_para_navegador.py` if they are going to use it in the web explorer.

See `docs/EXPLORACION_ONLINE.md` (in Spanish) for the full decision (why not a database, how it works inside, the layered architecture, and the concrete steps to actually publish it with a URL).

## Quick queries

General summary (the whole history if `impo_historico.parquet` exists, or the latest standalone month if not):

```powershell
python Data\consultar_impo.py --resumen
```

Search by importer:

```powershell
python Data\consultar_impo.py "IMPORTADOR"
```

Search by importer and NCM prefix:

```powershell
python Data\consultar_impo.py "IMPORTADOR" --ncm 8504
```

Run free-form SQL on the `impo` view:

```powershell
python Data\consultar_impo.py --sql "SELECT POS_NCM, count(*) filas FROM impo GROUP BY 1 ORDER BY filas DESC LIMIT 20"
```

## Final monthly table

On the consolidated history, with no period given: it takes the latest one available.

```powershell
python Data\tabla_final.py
```

A specific period from the history:

```powershell
python Data\tabla_final.py --periodo 202508
```

Local outputs:

```text
Data/impo_YYYYMM_tabla_final.parquet
Data/impo_YYYYMM_tabla_final.xlsx
```

## Filtering NCM codes

The repository includes a public example list:

```text
posiciones_interes.ejemplo.txt
```

To work with your own list, create a local copy:

```powershell
Copy-Item posiciones_interes.ejemplo.txt posiciones_interes.txt
```

Then edit `posiciones_interes.txt` and run:

```powershell
python filtrar_posiciones.py
```

Force Excel output:

```powershell
python filtrar_posiciones.py --xlsx
```

You can also pass a different codes file:

```powershell
python filtrar_posiciones.py mi_lista_ncm.txt
```

## Local working folder (`exports/`)

`exports/` is a folder meant for personal use: a place where anyone can collect their own files, try things out and save exports without the risk of pushing them to the public repository by mistake. All of its contents are ignored by Git (`/exports/` in `.gitignore`), except for the notice file inside it.

It is not required for the code to work: the scripts never read from or write to `exports/` automatically. It is simply a convention to avoid cluttering `Data/` (which is where the scripts and the pipeline's own outputs live) with personal files, drafts or test results.

## Quick validation

```powershell
python -B -m py_compile filtrar_posiciones.py Data\consultar_impo.py Data\consultar_impo_polars.py Data\tabla_final.py Data\descargar_historico_impo.py Data\_fuente_impo.py codigos\codigos_arca.py
python Data\descargar_historico_impo.py --actualizar
```

`--sin-descarga --force` (rebuilds from whatever `impo_YYYYMM.parquet` files are in `Data/`) is only useful as a check if you ran something with `--keep-mensuales` before: by default no standalone monthly files are left once they are merged into the history, so there is nothing to rebuild from.

For the notebooks, run them from start to finish before committing (for example with `jupyter nbconvert --to notebook --execute --inplace notebooks/*.ipynb`) and strip their outputs afterwards, following the repo's "clean notebooks" convention.

## A note on data

ARCA's data is public, but commercial subsets, internal analyses and generated files must not be versioned. The notebooks in `notebooks/` are versioned because they are usage tutorials rewritten for publication, with no outputs or proprietary data; any exploratory notebook with results or internal analyses goes in `exports/` (gitignored), not in `notebooks/`. This repo is meant to publish the code and keep proprietary data local.
