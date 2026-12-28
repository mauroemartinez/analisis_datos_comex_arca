# Análisis Datos Comex ARCA

<p>
  <a href="README.md"><img src="https://raw.githubusercontent.com/mauroemartinez/mauroemartinez/main/assets/lang/en.svg" alt="Read in English" height="30"></a>
  <a href="README.es.md"><img src="https://raw.githubusercontent.com/mauroemartinez/mauroemartinez/main/assets/lang/es-active.svg" alt="Español" height="30"></a>
</p>

Herramientas en Python para descargar, convertir, consultar y filtrar datos públicos de comercio exterior argentino publicados por ARCA.

## En simple

👉 **Probalo:** [mauroemartinez.github.io/analisis_datos_comex_arca/?demo=1](https://mauroemartinez.github.io/analisis_datos_comex_arca/?demo=1). Es una página gratis de GitHub, sin servidor, con un ejemplo chico ya cargado: guantes de goma y de nitrilo desde enero de 2024 (menos de 300 KB).

Con este repo podés:

1. **Bajar los datos oficiales de importaciones de ARCA, gratis**, del rango de meses que le digas.
2. **Convertirlos a Parquet comprimido y unirlos en un solo histórico**, que ocupa lo menos posible (de 2018 a hoy, unos 2 GB) y se consulta en segundos con DuckDB o Polars.
3. **Explorarlos en la misma página que el link de arriba, pero con tus datos y en tu compu:** abrís los archivos que bajaste y filtrás por importador, posición NCM, país, aduana y fechas, con gráficos y exportación a CSV. Nada se sube a ningún lado.
4. **Consultarlos con Python o SQL** y exportarlos a Excel.
5. **Verlo como tablero, tres veces:** las mismas cinco páginas de las importaciones de Argentina armadas en Tableau ([publicado](https://public.tableau.com/app/profile/mauro.martinez2385/viz/importaciones_argentina/Panorama)), en Power BI y como app de Streamlit ([publicada](https://importaciones-argentina-globalaize.streamlit.app/)), los tres desde código y comparados [más abajo](#el-mismo-tablero-en-tableau-power-bi-y-streamlit).

El paso a paso, con capturas: [docs/TUTORIAL.md](docs/TUTORIAL.md).

Fuente oficial: Información Agregada de Comercio Exterior de ARCA.

https://arca.gob.ar/operadoresComercioExterior/informacionAgregada/informacion-agregada.asp

Este repositorio está preparado para publicarse: no incluye bases mensuales, salidas generadas, ni listas comerciales reales de posiciones NCM. Los notebooks en `notebooks/` sí se versionan (a propósito): son tutoriales de uso, revisados y sin outputs, no exploraciones con datos propios.

## Stack

Python con DuckDB, Polars, pandas y PyArrow sobre Parquet (zstd); notebooks de Jupyter con Matplotlib; el explorador web es una sola página estática con DuckDB-WASM y gráficos SVG propios, publicada en GitHub Pages por un workflow de GitHub Actions (`.github/workflows/pages.yml`). Los tableros salen de Python: el libro de Tableau como XML sobre una extracción Hyper, el proyecto de Power BI como TMDL y JSON, y una app de Streamlit con DuckDB y Plotly.

## Para qué sirve

- Descargar y mantener al día **un único** `Data/impo_historico.parquet` con todas las importaciones mensuales de ARCA (`--actualizar`, ver más abajo).
- Consultar ese histórico por importador, NCM, resumen general o SQL libre.
- Generar una tabla final mensual con una fila por ítem.
- Filtrar posiciones NCM desde una lista local editable.
- Explorarlo desde tutoriales (`notebooks/`) o desde un explorador web sin backend (`explorer/`), que podés [probar online con datos de ejemplo](https://mauroemartinez.github.io/analisis_datos_comex_arca/?demo=1). Un [tutorial paso a paso](docs/TUTORIAL.md) muestra cómo.

## El mismo tablero en Tableau, Power BI y Streamlit

Las importaciones de Argentina de 2019 a 2026, armadas tres veces: en Tableau, en Power BI y como app de Streamlit. El mismo dato (un resumen hecho con DuckDB), las mismas cinco páginas, el mismo estilo de GlobalAIze y las mismas cifras. Los tres salen de código, así que lo que cambia de uno a otro es la herramienta y no el análisis.

<table>
  <tr>
    <th width="50%"><img src="https://img.icons8.com/color/48/power-bi.png" width="26" alt="" align="absmiddle"> Power BI</th>
    <th width="50%"><img src="https://img.icons8.com/color/48/tableau-software.png" width="26" alt="" align="absmiddle"> Tableau</th>
  </tr>
  <tr>
    <td><img src="assets/tres-tableros/power-bi-importaciones.gif" alt="El informe de Power BI, página por página"></td>
    <td><img src="assets/tres-tableros/tableau-importaciones.gif" alt="El tablero de Tableau, página por página"></td>
  </tr>
  <tr>
    <td>Proyecto en <a href="powerbi/"><code>powerbi/</code></a>: abrir <code>Importaciones_Argentina.pbip</code> con Power BI Desktop.</td>
    <td><a href="https://public.tableau.com/app/profile/mauro.martinez2385/viz/importaciones_argentina/Panorama">Publicado en Tableau Public</a>. Código en <a href="tableau/"><code>tableau/</code></a>.</td>
  </tr>
</table>

<table>
  <tr>
    <th><img src="https://img.icons8.com/color/48/streamlit.png" width="26" alt="" align="absmiddle"> Streamlit</th>
  </tr>
  <tr>
    <td><img src="assets/tres-tableros/streamlit-importaciones.gif" alt="La app de Streamlit, página por página"></td>
  </tr>
  <tr>
    <td><a href="https://importaciones-argentina-globalaize.streamlit.app/">Publicada en Streamlit Community Cloud</a>, en castellano e inglés, con tema oscuro y claro. Código en <a href="streamlit_app/"><code>streamlit_app/</code></a>.</td>
  </tr>
</table>

Cada GIF hace el mismo recorrido: el panorama, un clic en Brasil (toda la página pasa a ser Brasil), orígenes, productos, logística y método. El informe de Power BI no está publicado en la web: compartirlo en privado pide una licencia paga, y «Publicar en la web» lo tiene que habilitar un administrador. Queda acá como proyecto, para que cualquiera lo abra. La app de Streamlit se duerme si nadie la usa y tarda unos segundos en despertarse.

### De unos 710 GiB de texto a un archivo de 5 MB

| Paso | Qué es | Filas | Tamaño |
|---|---|---:|---:|
| Los `.lst` mensuales de ARCA | Texto crudo, una fila por concepto de arancel | | unos 710 GiB ([estimado](#cuánto-espacio-ahorra-parquet-frente-al-lst-crudo)) |
| `Data/impo_historico.parquet` | Las mismas filas en Parquet ordenado y comprimido con zstd | 683,9 millones | 2,17 GiB |
| `tableau/importaciones_argentina.parquet` | Resumen de DuckDB desde 2019: una fila por mes, capítulo, origen y vía de transporte | 539.822 | 5,1 MB |
| `streamlit_app/datos/importaciones.parquet` | El mismo resumen, solo con las columnas que consulta la app. Está en el repo, así la app corre con solo clonarlo | 538.026 | 3,6 MB |
| Los tableros en sí | El libro de Tableau (XML), el proyecto de Power BI (TMDL y JSON) y la app de Streamlit (Python) | | 169 KB, 678 KB (348 KB son el tema de colores) y 98 KB de texto |

DuckDB hace el paso del medio en menos de dos minutos en una notebook, sin servidor de base de datos. Lee 655 millones de filas (de 2019 en adelante), deja una fila por ítem (el FOB se repite en cada concepto de arancel del ítem, así que sumar filas lo contaría varias veces) y agrupa 43 millones de ítems en el resumen. Parquet es la razón de que los archivos pesen tan poco: es columnar, guarda los tipos y va comprimido, así que Power BI lee fechas y números tal cual, sin adivinar separadores ni decimales, y la app de Streamlit carga la tabla entera en memoria en una fracción de segundo. Tableau recibe el mismo resumen como extracción Hyper (10,7 MB), que es lo que exige Tableau Public. En CSV pesaría 74 MB.

La energía eléctrica (NCM 2716) queda afuera: sus declaraciones suman unos USD 40 mil millones con ítems repetidos por más de lo que la interconexión puede transportar, y eso duplicaba el peso de los combustibles. Los tres tableros tienen una página de Método que lo muestra.

### El mismo panel, de tres maneras

| Panel | Tableau | Power BI | Streamlit |
|---|---|---|---|
| Tarjetas | Hojas de texto. "Principal origen" y "principal rubro" son expresiones `FIXED` anidadas que devuelven una sola marca | Visuales de tarjeta sobre medidas DAX (`TOPN`). La tarjeta centra su valor, así que los rótulos también van centrados | Tarjetas en HTML que salen de las mismas consultas que los rankings. Con un filtro puesto, la tarjeta muestra el origen elegido y su peso |
| Evolución mensual | Doble eje: un área para el mes, una línea para un cálculo de tabla `WINDOW_AVG` y líneas de referencia en cuatro cambios de reglas | Un gráfico de áreas con dos series (a la media móvil, una medida con `DATESINPERIOD`, se le apaga la sombra) y líneas constantes en el eje X | Una consulta con una función de ventana (`avg(...) OVER (ORDER BY fecha ROWS BETWEEN 11 PRECEDING AND CURRENT ROW)`), dibujada con Plotly |
| Rankings | Barras con un filtro de N primeros | Barras con una medida `RANKX`. El fin del eje es otra medida, así la etiqueta siempre entra fuera de la barra | `ORDER BY ... DESC` y las primeras filas. La etiqueta se escribe en el margen derecho, así entra en una pantalla ancha y en un teléfono |
| Un clic filtra la página | Una acción de filtro por cada hoja de origen, con la lista de hojas de destino | Nativo: un ajuste del informe hace que el clic filtre los demás visuales en vez de resaltarlos | Un clic en una barra o en el mapa cambia uno de los dos filtros que están arriba de todas las páginas y que viajan en la URL |
| Después del clic | Los filtros de N primeros se calculan antes que la acción: la lista muestra los 7 principales del total, filtrados, y la tarjeta de "principal rubro" no puede seguir al clic | Las medidas se vuelven a calcular en el contexto nuevo: los 7 principales se reordenan y la tarjeta muestra el principal rubro de lo elegido | Todas las consultas llevan el mismo `WHERE`, menos la que compara esa dimensión: esa conserva todas sus filas y resalta lo elegido |
| Mapa | Mapa relleno con las capas base apagadas: solo los países, sobre el panel de vidrio | Mapa relleno de Bing sobre su lienzo oscuro, coloreado con formato condicional | Mapa coroplético de Plotly por código ISO, sin capas de base |
| Líneas por socio | Etiqueta solo en el último año, con un campo calculado | Lo mismo, con una medida que queda vacía salvo en el último año, usada como etiqueta personalizada | Un punto y una etiqueta en el último año de cada línea |
| Evolución de un origen o de un rubro | Un panel que muestra lo que se elige con un clic en el mapa o en el mapa de árbol | Lo mismo, por filtro cruzado | Gráficos chicos uno al lado del otro: los seis principales, cada uno con su escala, y lo elegido resaltado |
| Mapa de árbol | Rubro y después capítulo, con etiquetas blancas | Por capítulo. Power BI escribe las etiquetas de adentro del mapa de árbol con el color de fondo del tema, así que el degradé va en tonos más claros | Rubro y después capítulo, en un solo tono (el tamaño ya dice cuánto pesa). Un clic agranda un rubro |
| Matrices de calor | Marcas cuadradas con paleta continua | Visuales de matriz con escala de color de fondo | Mapas de calor de Plotly. El número de cada celda va en blanco o en casi negro, el que mejor se lea sobre esa celda |
| Lo que más cambió | Los 11 capítulos de más de USD 1.000 millones | Los 7 que más cambiaron: las barras de Power BI no bajan de unos 20 píxeles por categoría | Los 11 capítulos de más valor de lo elegido (sin filtros, los mismos 11) |
| Peso de cada vía por año | Barras apiladas con un peso calculado con una expresión `FIXED` | Columnas apiladas al 100 %: el peso lo calcula el visual, sin medida | Columnas apiladas con `sum(...) OVER (PARTITION BY año)`. El porcentaje va adentro solo donde entra |
| Energía eléctrica contra combustibles | Doble eje sincronizado | Gráfico combinado con el eje secundario apagado, para que las dos series compartan la escala | Columnas y línea sobre un solo eje. La línea se rotula solo donde supera a las columnas |

### Qué cambia al trabajar con cada uno

- **Dónde vive la lógica.** En Power BI vive en el modelo: un esquema estrella (hechos, calendario, origen, producto y vía) con 57 medidas DAX que reusan todos los visuales. En Tableau es una extracción plana y 31 campos calculados, más cerca de cada hoja. En Streamlit es SQL: 14 consultas en un módulo, que DuckDB corre sobre una tabla en memoria, y la app muestra cada consulta al lado de su gráfico (el botón "SQL y datos").
- **Las ventanas de tiempo.** En Power BI "los últimos 12 meses" es una medida sobre una tabla de calendario, anclada al último mes con datos. En Tableau las dos ventanas de 12 meses vienen ya calculadas como columnas del resumen, y así las expresiones LOD quedan simples. En Streamlit se agregan dos columnas de verdadero o falso al cargar la tabla, y las consultas filtran por ellas.
- **El orden de operaciones.** Tableau tiene una secuencia fija (filtros de contexto, `FIXED`, N primeros y filtros de dimensión, cálculos de tabla) y el diseño tiene que respetarla. DAX evalúa cada medida en el contexto de filtro de su celda, así que un clic cambia todo por defecto y se escribe `REMOVEFILTERS` donde no se quiere. En SQL no hay nada implícito: cada consulta dice en su `WHERE` por qué está filtrada.
- **El diseño.** Tableau y Power BI llegan al vidrio de la misma manera: una imagen de fondo por página con los paneles, los títulos y las tipografías de la marca, y los visuales transparentes encima. En Power BI un tema en JSON le da estilo a todos los visuales de una vez; en Tableau cada hoja se formatea por separado, y Tableau Public dibuja el texto algo más grande que Desktop, así que hay que dejarle margen. Streamlit no tiene lienzo: el diseño son columnas que se reacomodan en un teléfono, el vidrio es CSS, y sumar un segundo idioma y un tema claro fue cuestión de dos diccionarios.
- **Como código.** El formato PBIP de Power BI (TMDL y PBIR) está documentado. El `.twb` de Tableau es un XML sin documentación pública. En los dos casos, la lista de propiedades válidas se leyó de la propia instalación (el esquema XML de Tableau, el esquema de temas de Power BI) en vez de adivinarla. La app de Streamlit es Python común, unas 1.500 líneas en seis módulos.
- **Verificar los números.** El modelo local de Power BI responde consultas DAX desde afuera, así que sus cifras se compararon con DuckDB una por una. Tableau Public Desktop no tiene esa puerta: se capturó y se leyó cada página. La app de Streamlit tiene 63 pruebas: corren todas las páginas en los dos idiomas y comparan su SQL con pandas y con las cifras de referencia.
- **Publicar.** Tableau Public es gratis, pero todo lo que está ahí es público, y los datos se pueden bajar salvo que el autor lo desactive. En Power BI, compartir un informe en privado pide una licencia paga, y «Publicar en la web» lo deja a la vista de cualquiera y lo tiene que habilitar un administrador. Streamlit Community Cloud es gratis para un repo público, y el archivo de datos tiene que estar en ese repo: por eso la app lee un agregado y no el histórico completo.

### Los números son los mismos

`python tableau/cifras_de_referencia.py` vuelve a calcular las cifras principales, en SQL con DuckDB. Los tres tableros las muestran: USD 63.400 millones importados en los últimos 12 meses (1,9 % menos que en los 12 anteriores), China como primer origen con el 25,3 % (5,9 puntos más que en 2019) y el 48,3 % por vía marítima. Después de un clic en Brasil (lo comprueban las pruebas de la app de Streamlit): USD 13.500 millones (14,3 % menos), el 40,9 % en vehículos y el 56,0 % por camión.

### Para rearmarlos

```bash
pip install -r tableau/requirements.txt
python tableau/preparar_datos.py         # resumen de DuckDB en CSV, Hyper y Parquet (necesita Data/impo_historico.parquet)
python tableau/fondos.py                 # fondos de las páginas (necesita IBM Plex Sans y Newsreader, de Google Fonts, en tableau/marca/fuentes/)
python tableau/generar_twb.py            # tableau/importaciones_argentina.twb, para Tableau Public Desktop
python powerbi/generar_pbip.py           # powerbi/Importaciones_Argentina.pbip, para Power BI Desktop
python streamlit_app/exportar_datos.py   # la tabla que lee la app de Streamlit
```

La app de Streamlit corre con solo clonar el repo, porque su archivo de datos está adentro:

```bash
pip install -r streamlit_app/requirements.txt
streamlit run streamlit_app/app.py
pip install pytest && python -m pytest streamlit_app/tests -q
```

`tableau/diseno.py` es la única fuente de verdad de posiciones, colores y textos del libro de Tableau y del informe de Power BI: lo leen los dos generadores, y por eso los paneles caen en el mismo lugar. Una prueba comprueba que la app de Streamlit usa los mismos colores. El generador de Power BI escribe la carpeta del resumen en el parámetro `CarpetaDatos` del modelo: hay que correrlo en la máquina propia y apretar Actualizar la primera vez que se abre el proyecto.

<sub>Íconos de <a href="https://icons8.com">Icons8</a>. Power BI, Tableau y Streamlit son marcas de sus dueños.</sub>

## Estructura

```text
.
|-- assets/                           (capturas de pantalla usadas en este README)
|-- Data/
|   |-- descargar_historico_impo.py   (descarga + consolida el histórico único)
|   |-- consultar_impo.py             (consultas rápidas por importador/NCM/SQL)
|   |-- consultar_impo_polars.py      (mismo resumen, referencia con polars)
|   |-- tabla_final.py                (tabla de una fila por ítem, un período)
|   |-- _fuente_impo.py               (resuelve histórico vs. mensual suelto)
|   `-- impo_historico.parquet y demás datos locales, no versionados
|-- codigos/
|   `-- codigos_arca.py               (diccionarios de códigos ARCA/AFIP)
|-- notebooks/
|   |-- 01_introduccion.ipynb         (básico: cargar, fechas, filtros)
|   |-- 02_analisis_intermedio.ipynb  (series de tiempo, países, NCM)
|   `-- 03_avanzado.ipynb             (rendimiento, memoria acotada, outliers)
|-- explorer/
|   |-- index.html                    (dashboard con filtros y gráficos, DuckDB-WASM, sin backend)
|   |-- dividir_para_navegador.py     (parte impo_historico.parquet en un .parquet por año)
|   `-- data/                         (salida de dividir_para_navegador.py, no versionada)
|-- docs/
|   `-- EXPLORACION_ONLINE.md         (arquitectura de exploración online/self-hosted)
|-- exports/
|   `-- carpeta de trabajo local no versionada (ver más abajo)
|-- tableau/
|   |-- preparar_datos.py              (resumen con DuckDB: CSV, extracción Hyper y Parquet)
|   |-- diseno.py, fondos.py           (diseño, textos y fondos de las páginas, compartidos con Power BI)
|   |-- generar_twb.py                 (escribe el libro de Tableau)
|   |-- cifras_de_referencia.py        (las cifras principales otra vez, en SQL, para comprobar los tres tableros)
|   `-- importaciones_argentina.twb    (el libro generado)
|-- powerbi/
|   |-- generar_pbip.py                (escribe el modelo, las medidas y las páginas)
|   `-- Importaciones_Argentina.pbip   (el proyecto generado, con sus carpetas SemanticModel y Report)
|-- streamlit_app/
|   |-- app.py                         (la app: encabezado, filtros y cinco páginas)
|   |-- consultas.py                   (una consulta SQL por panel, corrida con DuckDB)
|   |-- graficos.py, estilo.py         (gráficos de Plotly y el CSS de la marca, oscuro y claro)
|   |-- textos.py                      (castellano e inglés)
|   |-- exportar_datos.py              (escribe datos/importaciones.parquet a partir del resumen)
|   `-- tests/                         (todas las páginas en los dos idiomas, y las cifras contra pandas)
|-- filtrar_posiciones.py
|-- posiciones_interes.ejemplo.txt
|-- requirements.txt
|-- README.md                         (en inglés)
`-- README.es.md                      (este archivo, en español)
```

Los datos y salidas están ignorados por Git: `.csv`, `.xlsx`, `.parquet`, `.lst`, `.zip`, bases locales y exports generados. `*.ipynb` está ignorado salvo lo que hay en `notebooks/`.

## Instalación

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Descargar y convertir importaciones

El producto final de este pipeline es **un solo archivo**: `Data/impo_historico.parquet`, con todos los meses ya unidos. Todo lo demás (ZIP, LST, Parquet mensual) es un archivo de trabajo intermedio, y se borra solo apenas queda incorporado al histórico.

### Un solo comando, para todo: `--actualizar`

Ya sea que sea la primera vez (`impo_historico.parquet` todavía no existe) o
que ya tengas un histórico y quieras traer los meses nuevos publicados desde
la última vez, el comando es siempre el mismo:

```powershell
python Data\descargar_historico_impo.py --actualizar
```

- **Si `impo_historico.parquet` no existe**: hace la carga completa de todo
  el rango que ARCA tenga publicado (puede tardar horas y usar harto disco
  temporal para el `ORDER BY` final, aunque libera ese espacio solo al
  terminar; ver "Corrido en una máquina con 4 GB de RAM" más abajo para lo
  que implica en una máquina chica).
- **Si ya existe**: mira el último período cargado, descarga y convierte
  solo lo nuevo, y lo agrega **sin resortear los cientos de millones de
  filas previas** (ver "Por qué DuckDB y por qué Parquet" más abajo para el
  detalle de cómo). Es la forma pensada para correr esto cada tanto.
- Si ARCA todavía no publicó nada nuevo, termina enseguida sin tocar el
  archivo. Correrlo de más no rompe nada.

Otras banderas, para casos puntuales (la mayoría de las veces `--actualizar` solo alcanza):

- `--desde`/`--hasta YYYYMM`, `--mes YYYYMM` (repetible): para acotar a un rango o a meses puntuales en vez de todo lo publicado.
- `--sin-descarga --force`: no descarga nada, solo reconstruye el histórico desde los `impo_YYYYMM.parquet` que ya estén en `Data/` (resortea todo; para reparar el histórico, no para actualizarlo de rutina).
- `--keep-mensuales`: conserva los `impo_YYYYMM.parquet` de cada mes después de fusionarlos (por defecto se borran, para no duplicar espacio en disco).
- `--solo-listar`: lista los períodos que ARCA tiene publicados y termina, sin descargar nada.

No todos los meses tienen el archivo detallado por ítem/importador que usa este pipeline: **febrero a julio y septiembre de 2018** solo publican una versión "agregada" (sin nombre de importador ni detalle por ítem, solo totales por NCM y país, con columnas totalmente distintas). El script los detecta solos y los salta con un aviso, sin romperse; quedan como hueco conocido en el histórico.

### El archivo histórico único

`Data/impo_historico.parquet` tiene una fila por (declaración, ítem, concepto de arancel), igual que los Parquet mensuales, más una columna `PERIODO` (`YYYYMM`, texto) que identifica el mes de origen:

| Columna | Tipo | Notas |
|---|---|---|
| `PERIODO` | texto `YYYYMM` | Solo en el histórico consolidado, no en los Parquet mensuales sueltos. |
| `ADU` | texto | Código de aduana (ver `codigos/codigos_arca.py:ADUANAS`). |
| `DESTINACION` | texto | Número de declaración/despacho. |
| `NUM_ITEM` | entero | Ítem dentro de la declaración. |
| `FECHA` | texto `YYYYMM` | Igual que `PERIODO`, tal cual viene del `.lst`. |
| `NOMBRE_IMPORTADOR` | texto | Razón social. |
| `MEDIO_TRANSPORTE` | texto | Código (ver `codigos_arca.py:MEDIOS_TRANSPORTE`). |
| `UNIDAD_MEDIDA` | texto | Código (ver `codigos_arca.py:UNIDADES`). |
| `CANT_UNIDAD_MEDIDA` | double | Cantidad en esa unidad. |
| `FOB_UNITARIO_USD` | double | FOB del ítem; se repite en cada línea de tributo del mismo ítem. |
| `FOB_TOTAL_USD` | double | FOB total de la declaración; se repite en todos sus ítems. |
| `DIVISA` | texto | Moneda de la operación. |
| `PAIS_ORIGEN` / `PAIS_PROCEDENCIA` | texto | Código de país (ver `codigos_arca.py:PAISES`). |
| `POS_NCM` | texto | Posición arancelaria. |
| `ARANCEL_CONCEPTO` | texto | Tipo de tributo de esta línea. |
| `ARANCEL_MONTO` | double | Monto de ese tributo. |

`FECHA`/`PERIODO` son texto `YYYYMM`, no una fecha real. Para convertirlos a `DATE` (y así poder filtrar por rango, agrupar por año, etc.):

```sql
-- DuckDB / SQL: primer día del mes
strptime(PERIODO || '01', '%Y%m%d')::DATE

-- Filtrar un rango de fechas
SELECT * FROM read_parquet('Data/impo_historico.parquet')
WHERE PERIODO BETWEEN '202301' AND '202312';   -- todo 2023, comparación de texto YYYYMM

-- Agrupar por año (los primeros 4 caracteres de PERIODO)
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
# polars (lazy: no carga todo a RAM, solo las columnas que se usan)
import polars as pl
q = (
    pl.scan_parquet("Data/impo_historico.parquet")
    .with_columns(pl.col("PERIODO").str.strptime(pl.Date, "%Y%m").alias("fecha"))
    .filter(pl.col("fecha").is_between(pl.date(2023, 1, 1), pl.date(2023, 12, 31)))
)
```

Ver `notebooks/` para tutoriales completos, de básico a avanzado, con estos y otros ejemplos.

### Por qué DuckDB y por qué Parquet

Dos herramientas distintas, para dos trabajos distintos:

- **DuckDB** es el motor de *cómputo*: parsea el `.lst` (texto separado por `'`, con sniffing de tipos tolerante a columnas rotas, comillas literales y pies de reporte, ver más abajo), corre el `ORDER BY` de la consolidación, y resuelve consultas SQL ad hoc (`consultar_impo.py`) sin necesitar un servidor de base de datos ni cargar todo a RAM. Es la pieza que hace posible procesar archivos de varios GB en una máquina de 4 GB de RAM (ver la sección siguiente).
- **Parquet** es el formato de *almacenamiento*: columnar y comprimido (zstd), permite leer solo las columnas que hacen falta (column pruning) y saltear row groups enteros por rango de valores (predicate pushdown), en vez de leer el archivo entero para cada consulta. Además es el formato que hablan sin fricción DuckDB, pandas, polars y prácticamente cualquier herramienta de análisis moderna, así que sirve como interfaz estable entre este pipeline y lo que sea que alguien quiera hacer con los datos después.

Un detalle que vale la pena remarcar: el histórico consolidado (`agregar_al_historico`/`combinar_historico`) evita volver a ordenar los cientos de millones de filas ya existentes en cada actualización. Como los meses nuevos son siempre posteriores a todo lo que ya está en el histórico, alcanza con ordenar cada mes nuevo por separado (chico, entra cómodo en memoria) y pegarlo después del histórico existente: `PERIODO` ya queda creciente entre archivos, así que el resultado queda bien ordenado sin un `ORDER BY` completo sobre todo el dataset. Eso es lo que hace viable correr `--actualizar` seguido, en vez de re-sortear todo cada vez (que es justamente el paso que más RAM y disco temporal consume, ver la sección de 4 GB de RAM).

### Cuánto espacio ahorra Parquet frente al `.lst` crudo

El pipeline borra el `.lst` de cada mes apenas lo convierte (son texto plano sin comprimir, varios GB cada uno), así que no quedan todos guardados para medir el total exacto. Esta es una estimación a partir de una muestra de 7 meses de los que sí se pudo medir el tamaño real del `.lst` dentro del ZIP (sin necesidad de descomprimirlo, leyendo los metadatos del ZIP) contra el tamaño del Parquet mensual resultante:

| Período | `.lst` sin comprimir | Parquet mensual | Razón |
|---|---:|---:|---:|
| 2018-10 | 3.75 GiB | 55.6 MiB | 69x |
| 2018-11 | 3.18 GiB | 46.7 MiB | 68x |
| 2018-12 | 2.73 GiB | 40.6 MiB | 67x |
| 2021-05 | 4.70 GiB | 95.2 MiB | 51x |
| 2022-11 | 5.30 GiB | 20.8 MiB | 261x |
| 2023-08 | 6.84 GiB | 31.8 MiB | 220x |
| 2025-10 | 6.46 GiB | 45.3 MiB | 146x |

La razón varía mucho mes a mes (51x a 261x) según qué tan repetitivos son los valores de ese mes (más importadores/NCM distintos comprime peor). Tomando la razón ponderada por tamaño de esta muestra (≈100x) y aplicándola a los 88 meses con detalle transaccional que estaban cargados al momento de medir (6.36 GiB en Parquet mensual, antes de fusionarlos):

- **`.lst` crudo estimado (88 meses)**: entre ~320 GiB (extremo más comprimible) y ~1.66 TiB (extremo menos comprimible), con **~640 GiB** como estimación central.
- **`impo_historico.parquet` real (esos mismos 88 meses)**: **2.01 GiB** (616 millones de filas, 2018-01 a 2025-11).
- **Reducción**: entre ~160x y ~825x según el extremo, **~320x** en el caso central.

El histórico consolidado además pesa bastante menos que la simple suma de sus Parquet mensuales (2.01 GiB contra 6.36 GiB para esos 88 meses, ~3x menos): al quedar todo ordenado por `POS_NCM`/`DESTINACION`/ítem en un solo archivo, zstd encuentra muchos más valores repetidos consecutivos que en 88 archivos chicos ordenados cada uno por separado. Esto no es solo prolijidad: es la razón principal por la que "un solo archivo histórico" es más chico que "N archivos con la misma data".

(No cuenta los 7 meses de 2018 que solo tienen reporte agregado: son un formato distinto, mucho más chico, y no serían comparables.)

**Estado actual** (después de correr `--actualizar` por primera vez con esta versión): `impo_historico.parquet` tiene **683,858,821 filas, 97 meses, 2018-01 a 2026-08**, en **2.17 GiB**. Escalando la estimación de arriba proporcional al crecimiento en filas (683,858,821 / 616,041,305 ≈ 1.11x), el `.lst` crudo equivalente rondaría **~710 GiB** (rango ~355 GiB a ~1.8 TiB), es decir prácticamente el mismo orden de magnitud de reducción (~325x en el caso central). Esta cifra se va a volver a correr, no a recalcular a mano, en cada actualización futura: no hace falta mantenerla sincronizada a mano, es solo una foto de este momento.

### Corrido en una máquina con 4 GB de RAM

Este downloader se probó bajando el histórico completo (más de 100 meses, algunos con `.lst` de varios GB de texto plano) en una notebook con **4 GB de RAM en total**, muchas veces con menos de 1 GB libre por tener Chrome, VS Code y otras apps abiertas. Eso hizo salir a la luz varios problemas que un solo mes de prueba no muestra:

- **Ítems sin tributo asociado**: el campo de monto queda relleno de espacios en vez de vacío, y DuckDB no podía tipar la columna directamente desde el CSV. Se lee todo como `VARCHAR` y se castea con `TRY_CAST(NULLIF(TRIM(...), ''), tipo)`.
- **Pie de reporte al final de cada `.lst`**: líneas en blanco más un `"N rows selected."` después de la última fila real, que rompía el conteo de columnas esperado. Se filtra validando que `FECHA` tenga formato de período (`^[0-9]{6}$`).
- **Comillas literales en alguna razón social**: una empresa tiene un `"` como parte del nombre, y DuckDB lo tomaba como delimitador de cita en vez de texto plano. Se lee con `quotechar=""` para que no interprete ninguna comilla como tal.
- **Sin margen de RAM para meses de varios GB**: con `PRAGMA memory_limit` bajo (ajustado a mano según la RAM libre en el momento, entre 400 MB y 1 GB) y `threads=1`, DuckDB derrama a disco en vez de intentar usar toda la RAM disponible. Y lo más importante: **cada mes se convierte en un proceso de Python aparte** (`--convertir-uno PERIODO`, vía `subprocess.run`), así el sistema operativo libera toda esa memoria al terminar ese mes en particular, en vez de depender de que el runtime la libere solo entre iteraciones de un mismo proceso de larga duración.

Si corrés esto en una máquina todavía más chica, bajá `memory_limit` aún más en `Data/descargar_historico_impo.py` (buscá `PRAGMA memory_limit`).

## Notebooks

`notebooks/` tiene tres tutoriales, de básico a avanzado, pensados para leerse en orden:

1. **`01_introduccion.ipynb`**: cargar el histórico, columnas disponibles, fechas `YYYYMM` → `DATE`, filtros y agregados básicos.
2. **`02_analisis_intermedio.ipynb`**: series de tiempo, variación interanual, decodificar países/aduanas con `codigos_arca.py`, rankings por NCM e importador.
3. **`03_avanzado.ipynb`**: por qué el orden del archivo hace barato filtrar por fecha, `polars` lazy, procesar por partes con poca RAM, detección de outliers de precio, exportar subconjuntos grandes.

Se versionan sin outputs (correr y guardar limpio si se editan). Requieren `jupyterlab`, `matplotlib` y `polars` de `requirements.txt`:

```powershell
jupyter lab notebooks
```

## Explorar el dataset online o self-hosted (o desde un pendrive)

> **Probalo online, sin instalar nada:** [https://mauroemartinez.github.io/analisis_datos_comex_arca/?demo=1](https://mauroemartinez.github.io/analisis_datos_comex_arca/?demo=1) abre el explorador con un ejemplo ya cargado: guantes de goma y de nitrilo (NCM 4015), desde enero de 2024, solo importadores que son empresas (las personas físicas quedan afuera), menos de 300 KB. La misma página abre también tus propios Parquet locales, que nunca salen de tu computadora.
>
> **Tutorial paso a paso, con capturas:** [docs/TUTORIAL.md](docs/TUTORIAL.md): el explorador online, el explorador con el histórico completo y las consultas con Python y SQL (incluido por qué hay que juntar una fila por ítem antes de sumar el FOB).
>
> **Cómo se publica:** una GitHub Action (`.github/workflows/pages.yml`) copia `explorer/index.html` y el ejemplo de `explorer/demo/` a GitHub Pages en cada push que los toca. El ejemplo se rearma con `python explorer/armar_demo.py Data/impo_historico.parquet explorer/demo/guantes-4015.parquet`. El histórico completo no se publica (ver más abajo).

`explorer/index.html` es una página estática, sin backend, que corre **DuckDB directo en el navegador** (vía DuckDB-WASM) contra `impo_historico.parquet`, con filtros (importador, NCM, país, aduana, tipo de destinación, rango de fechas), gráficos (evolución mensual/trimestral/anual/interanual, top 15 importadores, top 15 NCM) y un indicador de variación contra el período anterior. Sin caja de SQL obligatoria: los filtros arman las consultas solos (aunque queda una sección "Avanzado" con SQL libre para quien lo quiera).

Filtros, con varios años cargados a la vez y selección múltiple en aduana / tipo de destinación:

<p align="center"><img src="docs/img/tutorial-1-inicio.jpg" alt="Filtros del explorador con varios años cargados y tipos de destinación seleccionados" width="700" /></p>

Tarjetas de métricas (importadores, ítems, despachos, FOB, variación) y el gráfico de evolución:

<p align="center"><img src="docs/img/tutorial-2-tarjetas-y-mensual.jpg" alt="Tarjetas de métricas y gráfico de evolución mensual" width="700" /></p>

Top 15 importadores y top 15 posiciones NCM por FOB:

<p align="center"><img src="docs/img/tutorial-4-rankings-y-resultados.jpg" alt="Gráficos de barras de top 15 importadores y top 15 posiciones NCM" width="700" /></p>

Tabla de resultados, con la consulta SQL que arman los filtros (editable) y "Exportar CSV":

<p align="center"><img src="docs/img/tutorial-5-resumen-y-sql.jpg" alt="Tabla de resultados y consulta SQL autogenerada" width="700" /></p>

Dos formas de usarla, sin escribir nada de código:

- **Local, sin internet para los datos** (pensada para llevarla en un pendrive): elegís el archivo Parquet con el selector de la página; nunca se sube a ningún lado, todo el cómputo es en tu navegador. Solo necesita internet una vez, para traer DuckDB-WASM.
- **Con una URL remota**: si el Parquet está publicado en algún object storage con soporte de Range requests, pidiendo por HTTP solo los row groups que cada consulta necesita (aprovecha el mismo orden por `PERIODO` que ya hace baratos los filtros de fecha en DuckDB nativo).

### Partir el histórico en un archivo por año, para usarlo local

`impo_historico.parquet` ya pesa más de 2 GiB, que es el límite que Chrome (y el resto de navegadores basados en Chromium) tiene para volcar un archivo a memoria de una sola vez. Para seguir usando el explorador local con el histórico completo, primero hay que partirlo:

```powershell
python explorer\dividir_para_navegador.py
```

Esto genera `explorer/data/impo_YYYY.parquet`, un archivo por año (medido sobre el histórico real: 2018 pesa ~104 MiB, el año más pesado hasta ahora, 2024, ~314 MiB, todos muy por debajo del límite del navegador). Conviene correrlo después de cada `--actualizar`, para que el año en curso quede al día.

En el selector de archivo de `explorer/index.html` se pueden elegir **varios años a la vez**: el explorador los junta con `read_parquet([...])` de DuckDB y los trata como una sola tabla, sin que el usuario tenga que hacer nada especial. Recomendación práctica: no cargar más de ~2 GiB acumulados de una sola vez en el navegador (es decir, no los 9 años juntos): no es solo el límite de un archivo individual, sino la memoria total que el navegador tiene que sostener para esa pestaña. Para análisis que necesiten combinar todo el histórico completo a la vez, usar los notebooks o `consultar_impo.py`/`tabla_final.py` en local: ahí el límite es la RAM de la máquina, no un techo fijo del navegador, y ya están pensados para correr con poca RAM (ver "Corrido en una máquina con 4 GB de RAM" más arriba).

Por qué el archivo partido/completo no se publica en este repositorio de GitHub: incluso partido por año, cada archivo pesa entre ~100 y ~330 MiB, por encima del límite de 100 MB por archivo que Git aplica sin extensiones (Git LFS o GitHub Releases lo permiten, pero suman una cuota/costo y una pieza más para mantener sincronizada en cada actualización mensual, sin necesidad real). Por eso este repositorio publica el *código* para generar el dato, no el dato en sí: cualquiera puede reconstruir exactamente el mismo `impo_historico.parquet` corriendo `python Data\descargar_historico_impo.py --actualizar`, y después partirlo local con `dividir_para_navegador.py` si lo va a usar en el explorador web.

Ver `docs/EXPLORACION_ONLINE.md` para la decisión completa (por qué no una base de datos, cómo funciona por dentro, la arquitectura en capas, y los pasos concretos para publicarla de verdad con una URL).

## Consultas rápidas

Resumen general (todo el histórico si `impo_historico.parquet` existe, o el último mes suelto si no):

```powershell
python Data\consultar_impo.py --resumen
```

Buscar por importador:

```powershell
python Data\consultar_impo.py "IMPORTADOR"
```

Buscar por importador y prefijo NCM:

```powershell
python Data\consultar_impo.py "IMPORTADOR" --ncm 8504
```

Ejecutar SQL libre sobre la vista `impo`:

```powershell
python Data\consultar_impo.py --sql "SELECT POS_NCM, count(*) filas FROM impo GROUP BY 1 ORDER BY filas DESC LIMIT 20"
```

## Tabla final mensual

Sobre el histórico consolidado, sin período: toma el último disponible.

```powershell
python Data\tabla_final.py
```

Un período puntual del histórico:

```powershell
python Data\tabla_final.py --periodo 202508
```

Salidas locales:

```text
Data/impo_YYYYMM_tabla_final.parquet
Data/impo_YYYYMM_tabla_final.xlsx
```

## Filtrar posiciones NCM

El repositorio incluye una lista pública de ejemplo:

```text
posiciones_interes.ejemplo.txt
```

Para trabajar con una lista propia, crear una copia local:

```powershell
Copy-Item posiciones_interes.ejemplo.txt posiciones_interes.txt
```

Luego editar `posiciones_interes.txt` y ejecutar:

```powershell
python filtrar_posiciones.py
```

Forzar salida Excel:

```powershell
python filtrar_posiciones.py --xlsx
```

También se puede pasar otro archivo de posiciones:

```powershell
python filtrar_posiciones.py mi_lista_ncm.txt
```

## Carpeta de trabajo local (`exports/`)

`exports/` es una carpeta pensada para uso personal: un lugar donde cada quien puede juntar archivos propios, probar cosas y guardar exportaciones sin riesgo de subirlas por error al repositorio público. Todo su contenido está ignorado por Git (`/exports/` en `.gitignore`), salvo este mismo aviso.

No es obligatoria para que el código funcione: los scripts nunca leen ni escriben en `exports/` automáticamente. Es simplemente una convención para no ensuciar `Data/` (que es donde viven los scripts y las salidas propias del pipeline) con archivos personales, borradores o resultados de prueba.

## Validación rápida

```powershell
python -B -m py_compile filtrar_posiciones.py Data\consultar_impo.py Data\consultar_impo_polars.py Data\tabla_final.py Data\descargar_historico_impo.py Data\_fuente_impo.py codigos\codigos_arca.py
python Data\descargar_historico_impo.py --actualizar
```

`--sin-descarga --force` (reconstruye desde los `impo_YYYYMM.parquet` que haya en `Data/`) solo sirve como chequeo si corriste algo con `--keep-mensuales` antes: por defecto no quedan mensuales sueltos una vez fusionados al histórico, así que no hay nada de qué reconstruir.

Para los notebooks, ejecutarlos de punta a punta antes de commitear (por ejemplo con `jupyter nbconvert --to notebook --execute --inplace notebooks/*.ipynb`) y despojarlos de outputs después, siguiendo la convención de "notebooks limpios" del repo.

## Nota sobre datos

Los datos de ARCA son públicos, pero los recortes comerciales, análisis internos, y archivos generados no deben versionarse. Los notebooks de `notebooks/` sí se versionan porque son tutoriales de uso reescritos para publicación, sin outputs ni datos propios; cualquier notebook exploratorio con resultados o análisis internos va en `exports/` (gitignored), no en `notebooks/`. Este repo está pensado para publicar el código y mantener los datos propios en local.
