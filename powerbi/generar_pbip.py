"""Genera el informe de Power BI de las importaciones de Argentina como proyecto PBIP: modelo, medidas y páginas.

Es el espejo del tablero de Tableau (carpeta tableau/): lee el mismo resumen que arma DuckDB, tiene las mismas cinco
páginas y pone cada visual en el mismo panel (las posiciones y los textos salen de tableau/diseno.py). Así, lo que
cambia entre uno y otro es la herramienta y no el análisis.

Qué escribe, en esta carpeta:
- Importaciones_Argentina.SemanticModel: modelo en estrella en TMDL (hechos, calendario, origen, producto y vía),
  con Power Query que lee el Parquet del resumen y las medidas DAX.
- Importaciones_Argentina.Report: cinco páginas en PBIR, con el fondo de vidrio de la marca y los visuales encima.
- Importaciones_Argentina.pbip: el archivo que abre Power BI Desktop.

Antes: python tableau/preparar_datos.py   (deja tableau/importaciones_argentina.parquet)
Uso:   python powerbi/generar_pbip.py     y abrir el .pbip con Power BI Desktop. La primera vez, Actualizar.

La carpeta de los datos queda en el parámetro CarpetaDatos del modelo. Por defecto es la carpeta tableau/ de este
repositorio en la máquina donde se corre; con la variable de entorno CARPETA_DATOS se escribe otra.
"""

import copy
import json
import os
import re
import shutil
import sys
import textwrap
import uuid
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
TAB = RAIZ / "tableau"
sys.path.insert(0, str(TAB))
sys.path.insert(0, str(TAB / "marca"))
import diseno as d  # noqa: E402
import fondos  # noqa: E402

NOMBRE = "Importaciones_Argentina"
SM = AQUI / f"{NOMBRE}.SemanticModel"
RP = AQUI / f"{NOMBRE}.Report"
TEMA = AQUI / "tema" / "GlobalAIze-Oscuro.json"
TEMA_BASE = AQUI / "tema" / "CY25SU12.json"
BARRA = chr(92)
CARPETA = os.environ.get("CARPETA_DATOS") or (str(TAB) + BARRA)
NS = uuid.UUID("3d2b8f60-7a41-4c9e-b1d5-9e0c4a7f2b18")

GRUPOS = ["Brasil", "China", "Unión Europea", "Estados Unidos", "Resto del mundo", "Áreas especiales"]
SOCIOS = GRUPOS[:4]
VIAS = list(d.COLOR_VIA)


def tag(*k):
    """Identificador estable: el mismo nombre da siempre el mismo, así el proyecto no cambia de más entre corridas."""
    return str(uuid.uuid5(NS, "/".join(k)))


def ind(texto, n):
    """Indenta un bloque con n tabulaciones (las líneas vacías quedan vacías)."""
    return "\n".join(("\t" * n + linea) if linea.strip() else "" for linea in textwrap.dedent(texto).strip("\n").split("\n"))


def q(nombre):
    """Nombre TMDL: entre comillas simples si no es una palabra simple."""
    return nombre if re.fullmatch(r"[A-Za-z0-9_]+", nombre) else "'" + nombre.replace("'", "''") + "'"


# ══════════════════════════════════════════════════════════════════════════════
# MODELO SEMÁNTICO
# ══════════════════════════════════════════════════════════════════════════════

# ── Expresiones: el parámetro de la carpeta y la consulta base, que no se carga ─
def expresion(nombre, doc, cuerpo, grupo, tipo, parametro=False):
    out = [f"/// {doc}"]
    if parametro:
        out.append(f"expression {q(nombre)} = {cuerpo}")
    else:
        out.append(f"expression {q(nombre)} =")
        out.append(ind(cuerpo, 2))
    out.append(f"\tlineageTag: {tag('expr', nombre)}")
    out.append(f"\tqueryGroup: {grupo}")
    out.append("")
    out.append(f"\tannotation PBI_ResultType = {tipo}")
    if parametro:
        out += ["", "\tannotation PBI_NavigationStepName = Navegación"]
    return "\n".join(out) + "\n"


EXPRESIONES = [
    ("CarpetaDatos", "Carpeta donde está el resumen (importaciones_argentina.parquet), con la barra final. Cambiala si clonás el repo en otra ruta.",
     json.dumps(CARPETA, ensure_ascii=False).replace(BARRA * 2, BARRA) + ' meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]',
     "Parámetros", "Text", True),

    ("Resumen", "El resumen que arma tableau/preparar_datos.py con DuckDB: una fila por mes, capítulo, país de origen y vía. Es el único acceso a disco del modelo; no se carga.", '''
        let
            // Parquet guarda los tipos: fechas, textos y números llegan listos, sin adivinar separadores ni decimales
            Origen = Parquet.Document(File.Contents(CarpetaDatos & "importaciones_argentina.parquet"))
        in
            Origen
     ''', "Fuente", "Table", False),
]


# ── Tablas ─────────────────────────────────────────────────────────────────────
def columna(tabla, nombre, tipo, doc=None, oculta=False, formato=None, clave=False, resumen="none", orden=None, categoria=None):
    out = []
    if doc:
        out.append(f"\t/// {doc}")
    out.append(f"\tcolumn {q(nombre)}")
    out.append(f"\t\tdataType: {tipo}")
    if clave:
        out.append("\t\tisKey")
    if oculta:
        out.append("\t\tisHidden")
    if formato:
        out.append(f"\t\tformatString: {formato}")
    out.append(f"\t\tlineageTag: {tag('col', tabla, nombre)}")
    if categoria:
        out.append(f"\t\tdataCategory: {categoria}")
    out.append(f"\t\tsummarizeBy: {resumen}")
    out.append(f"\t\tsourceColumn: {nombre}")
    if orden:
        out.append(f"\t\tsortByColumn: {q(orden)}")
    out += ["", "\t\tannotation SummarizationSetBy = User"]
    if tipo == "dateTime":
        out += ["", "\t\tannotation UnderlyingDateTimeDataType = Date"]
    return "\n".join(out) + "\n"


def tabla_m(nombre, doc, columnas, m, grupo, extra_cabecera=""):
    out = [f"/// {doc}", f"table {q(nombre)}", f"\tlineageTag: {tag('tabla', nombre)}"]
    if extra_cabecera:
        out.append(extra_cabecera)
    out.append("")
    out += columnas
    out.append(f"\tpartition {q(nombre)} = m")
    out.append("\t\tmode: import")
    out.append(f"\t\tqueryGroup: {grupo}")
    out.append("\t\tsource =")
    out.append(ind(m, 4))
    out += ["", "\tannotation PBI_ResultType = Table", ""]
    return "\n".join(out)


T = {}

T["Importaciones"] = tabla_m(
    "Importaciones",
    "Tabla de hechos: una fila por mes, capítulo, país de origen y vía de transporte, con el valor FOB y la cantidad de ítems. Fuente: despachos de importación de ARCA (datos abiertos).",
    [
        columna("Importaciones", "Fecha", "dateTime", "Primer día del mes. Se relaciona con Calendario.", oculta=True, formato="Short Date"),
        columna("Importaciones", "País de origen", "string", "Se relaciona con Origen.", oculta=True),
        columna("Importaciones", "Capítulo", "string", "Capítulo de la nomenclatura (dos dígitos de la posición NCM). Se relaciona con Producto.", oculta=True),
        columna("Importaciones", "Vía de transporte", "string", "Se relaciona con Vía.", oculta=True),
        columna("Importaciones", "FOB USD", "double", "Valor FOB en dólares. No incluye la energía eléctrica (posición 2716), que va en su propia columna.", oculta=True, formato="#,0.00", resumen="sum"),
        columna("Importaciones", "Ítems", "int64", "Cantidad de ítems de despacho.", oculta=True, formato="#,0", resumen="sum"),
        columna("Importaciones", "FOB energía eléctrica", "double", "Valor FOB declarado en la posición 2716. Queda aparte porque sus despachos no reflejan lo comerciado.", oculta=True, formato="#,0.00", resumen="sum"),
    ],
    '''
    let
        // Del resumen, solo las claves y los valores: los nombres y las agrupaciones viven en las dimensiones
        Columnas = Table.SelectColumns(Resumen, {"Fecha", "País de origen", "Capítulo", "Vía de transporte", "FOB USD", "Ítems", "FOB energía eléctrica"}),
        Tipos = Table.TransformColumnTypes(Columnas, {{"Fecha", type date}, {"País de origen", type text}, {"Capítulo", type text}, {"Vía de transporte", type text}, {"FOB USD", type number}, {"Ítems", Int64.Type}, {"FOB energía eléctrica", type number}})
    in
        Tipos
    ''', "Hechos")

T["Calendario"] = tabla_m(
    "Calendario",
    "Calendario continuo, del primer año con datos al último, marcado como tabla de fechas.",
    [
        columna("Calendario", "Fecha", "dateTime", "Día.", clave=True, formato="Short Date"),
        columna("Calendario", "Año", "int64", "Año.", formato="0"),
        columna("Calendario", "N.º de mes", "int64", "Número de mes, para ordenar.", oculta=True, formato="0"),
        columna("Calendario", "Mes", "string", "Mes abreviado.", orden="N.º de mes"),
        columna("Calendario", "Mes y año", "dateTime", "Primer día del mes: el eje continuo de los gráficos mensuales.", formato="mmm yyyy"),
    ],
    '''
    let
        // Años completos entre el primer mes y el último del resumen
        Desde = #date(Date.Year(List.Min(Resumen[Fecha])), 1, 1),
        Hasta = #date(Date.Year(List.Max(Resumen[Fecha])), 12, 31),
        Dias = List.Dates(Desde, Duration.Days(Hasta - Desde) + 1, #duration(1, 0, 0, 0)),
        Tabla = Table.FromList(Dias, Splitter.SplitByNothing(), {"Fecha"}),
        Anio = Table.AddColumn(Tabla, "Año", each Date.Year([Fecha]), Int64.Type),
        NumeroDeMes = Table.AddColumn(Anio, "N.º de mes", each Date.Month([Fecha]), Int64.Type),
        Mes = Table.AddColumn(NumeroDeMes, "Mes", each Text.Start(Date.MonthName([Fecha], "es-AR"), 3), type text),
        MesYAnio = Table.AddColumn(Mes, "Mes y año", each Date.StartOfMonth([Fecha]), type date),
        Tipos = Table.TransformColumnTypes(MesYAnio, {{"Fecha", type date}})
    in
        Tipos
    ''', "Dimensiones", extra_cabecera="\tdataCategory: Time")

T["Origen"] = tabla_m(
    "Origen",
    "Países de origen, con su región y su grupo (los tres socios principales, la Unión Europea como bloque y el resto).",
    [
        columna("Origen", "País de origen", "string", "País de origen. Tierra del Fuego y las zonas francas figuran acá porque así vienen en la base.", clave=True),
        columna("Origen", "País (mapa)", "string", "Nombre en inglés, para que el mapa lo ubique. Vacío en lo que no es un país.", oculta=True, categoria="Country"),
        columna("Origen", "Región", "string", "Región del mundo.", orden="Orden de la región"),
        columna("Origen", "Grupo de origen", "string", "Brasil, China, Estados Unidos, la Unión Europea como bloque, las áreas aduaneras especiales y el resto.", orden="Orden del grupo"),
        columna("Origen", "Orden del grupo", "int64", "Orden fijo de los grupos: el mismo de los colores de la marca.", oculta=True, formato="0"),
        columna("Origen", "Orden de la región", "int64", "Regiones ordenadas por lo importado en los últimos 12 meses.", oculta=True, formato="0"),
    ],
    '''
    let
        Unicos = Table.Distinct(Table.SelectColumns(Resumen, {"País de origen", "País (mapa)", "Región", "Grupo de origen"}), {"País de origen"}),
        // Orden fijo de los grupos, el mismo que usa la marca para sus colores
        Grupos = {"Brasil", "China", "Unión Europea", "Estados Unidos", "Resto del mundo", "Áreas especiales"},
        ConGrupo = Table.AddColumn(Unicos, "Orden del grupo", each List.PositionOf(Grupos, [Grupo de origen]) + 1, Int64.Type),
        // Las regiones se ordenan por lo importado en los últimos 12 meses
        Ultimo = List.Max(Resumen[Fecha]),
        Recientes = Table.SelectRows(Resumen, each [Fecha] > Date.AddMonths(Ultimo, -12)),
        PorRegion = Table.Group(Recientes, {"Región"}, {{"FOB", each List.Sum([FOB USD]), type number}}),
        Ranking = Table.AddIndexColumn(Table.Sort(PorRegion, {{"FOB", Order.Descending}}), "Orden de la región", 1, 1, Int64.Type),
        Unidas = Table.ExpandTableColumn(Table.NestedJoin(ConGrupo, {"Región"}, Ranking, {"Región"}, "R", JoinKind.LeftOuter), "R", {"Orden de la región"}),
        Completas = Table.ReplaceValue(Unidas, null, 99, Replacer.ReplaceValue, {"Orden de la región"}),
        Tipos = Table.TransformColumnTypes(Completas, {{"País de origen", type text}, {"País (mapa)", type text}, {"Región", type text}, {"Grupo de origen", type text}, {"Orden del grupo", Int64.Type}, {"Orden de la región", Int64.Type}})
    in
        Tipos
    ''', "Dimensiones")

T["Producto"] = tabla_m(
    "Producto",
    "Capítulos de la nomenclatura (dos dígitos de la posición NCM) y los rubros que los agrupan.",
    [
        columna("Producto", "Capítulo", "string", "Nombre corto del capítulo.", clave=True),
        columna("Producto", "N.º de capítulo", "string", "Los dos dígitos iniciales de la posición NCM."),
        columna("Producto", "Rubro", "string", "Grupo de capítulos.", orden="Orden del rubro"),
        columna("Producto", "Orden del rubro", "int64", "Rubros ordenados por lo importado en los últimos 12 meses.", oculta=True, formato="0"),
    ],
    '''
    let
        Unicos = Table.Distinct(Table.SelectColumns(Resumen, {"Capítulo", "N.º de capítulo", "Rubro"}), {"Capítulo"}),
        // Los rubros se ordenan por lo importado en los últimos 12 meses
        Ultimo = List.Max(Resumen[Fecha]),
        Recientes = Table.SelectRows(Resumen, each [Fecha] > Date.AddMonths(Ultimo, -12)),
        PorRubro = Table.Group(Recientes, {"Rubro"}, {{"FOB", each List.Sum([FOB USD]), type number}}),
        Ranking = Table.AddIndexColumn(Table.Sort(PorRubro, {{"FOB", Order.Descending}}), "Orden del rubro", 1, 1, Int64.Type),
        Unidas = Table.ExpandTableColumn(Table.NestedJoin(Unicos, {"Rubro"}, Ranking, {"Rubro"}, "R", JoinKind.LeftOuter), "R", {"Orden del rubro"}),
        Completas = Table.ReplaceValue(Unidas, null, 99, Replacer.ReplaceValue, {"Orden del rubro"}),
        Tipos = Table.TransformColumnTypes(Completas, {{"Capítulo", type text}, {"N.º de capítulo", type text}, {"Rubro", type text}, {"Orden del rubro", Int64.Type}})
    in
        Tipos
    ''', "Dimensiones")

T["Vía"] = tabla_m(
    "Vía",
    "Vías de transporte, con el grupo que se usa en los gráficos.",
    [
        columna("Vía", "Vía de transporte", "string", "Vía de transporte tal como la declara el despacho.", clave=True),
        columna("Vía", "Vía (grupo)", "string", "Marítima, camión, aérea, ductos y el resto.", orden="Orden de la vía"),
        columna("Vía", "Orden de la vía", "int64", "Orden fijo de las vías: el mismo de los colores de la marca.", oculta=True, formato="0"),
    ],
    '''
    let
        Unicas = Table.Distinct(Table.SelectColumns(Resumen, {"Vía de transporte", "Vía (grupo)"}), {"Vía de transporte"}),
        Grupos = {"Marítima", "Camión", "Aérea", "Ductos", "Otras y sin informar"},
        ConOrden = Table.AddColumn(Unicas, "Orden de la vía", each List.PositionOf(Grupos, [#"Vía (grupo)"]) + 1, Int64.Type),
        Tipos = Table.TransformColumnTypes(ConOrden, {{"Vía de transporte", type text}, {"Vía (grupo)", type text}, {"Orden de la vía", Int64.Type}})
    in
        Tipos
    ''', "Dimensiones")


# ── Medidas ────────────────────────────────────────────────────────────────────
def medida(nombre, doc, dax, formato=None, carpeta=None):
    out = [f"\t/// {doc}"]
    if "\n" in dax.strip():
        out.append(f"\tmeasure {q(nombre)} =")
        out.append(ind(dax, 3))
    else:
        out.append(f"\tmeasure {q(nombre)} = {dax.strip()}")
    if formato:
        out.append(f"\t\tformatString: {formato}")
    if carpeta:
        out.append(f"\t\tdisplayFolder: {carpeta}")
    out.append(f"\t\tlineageTag: {tag('medida', nombre)}")
    return "\n".join(out) + "\n"


def lista_dax(valores):
    return "{ " + ", ".join(f'"{v}"' for v in valores) + " }"


def color_por(campo, colores, resto):
    """SWITCH de DAX que devuelve el color de la marca de cada categoría."""
    pares = ", ".join(f'"{k}", "{v}"' for k, v in colores.items() if v != resto)
    return f'SWITCH ( SELECTEDVALUE ( {campo} ), {pares}, "{resto}" )'


def principal(tabla_y_columnas, nombre_col, quita):
    """Texto de tarjeta: el primero de un ranking y su peso."""
    return f'''
        VAR Tabla = ADDCOLUMNS ( ALL ( {tabla_y_columnas} ), "@fob", [FOB 12 meses] )
        VAR Primero = TOPN ( 1, Tabla, [@fob], DESC )
        VAR Total = CALCULATE ( [FOB 12 meses], REMOVEFILTERS ( {quita} ) )
        RETURN
            MAXX ( Primero, {nombre_col} ) & "  " & FORMAT ( DIVIDE ( MAXX ( Primero, [@fob] ), Total ), "0.0%", "es-AR" )
        '''


B, U12, PESOS, RANK, SERIE, METODO, TARJETAS, ETIQ, COLORES, EJES = (
    "1. Base", "2. Últimos 12 meses", "3. Participaciones", "4. Para los gráficos", "5. Serie mensual", "6. Método",
    "7. Tarjetas", "8. Etiquetas", "9. Colores", "4. Para los gráficos\\Ejes")

MEDIDAS = [
    # 1. Base
    medida("FOB USD", "Valor FOB importado, en dólares, en el contexto actual. No incluye la energía eléctrica.",
           "SUM ( Importaciones[FOB USD] )", "#,0", B),
    medida("Ítems", "Cantidad de ítems de despacho.", "SUM ( Importaciones[Ítems] )", "#,0", B),
    medida("Último mes", "Último mes con datos, sin importar los filtros. Ancla de todas las ventanas de 12 meses.",
           "CALCULATE ( MAX ( Importaciones[Fecha] ), REMOVEFILTERS () )", "mmm yyyy", B),

    # 2. Últimos 12 meses
    medida("FOB 12 meses", "Valor FOB del último año móvil con datos.", '''
        VAR Ultimo = [Último mes]
        RETURN
            CALCULATE ( [FOB USD], DATESINPERIOD ( Calendario[Fecha], Ultimo, -12, MONTH ) )
        ''', "#,0", U12),
    medida("FOB 12 meses anteriores", "Valor FOB de los 12 meses previos al último año móvil.", '''
        VAR Ultimo = EDATE ( [Último mes], -12 )
        RETURN
            CALCULATE ( [FOB USD], DATESINPERIOD ( Calendario[Fecha], Ultimo, -12, MONTH ) )
        ''', "#,0", U12),
    medida("FOB 12 meses (mil M)", "Valor FOB del último año móvil, en miles de millones de dólares.",
           "DIVIDE ( [FOB 12 meses], 1000000000 )", "#,0.0", U12),
    medida("Variación", "Último año móvil contra los 12 meses anteriores.",
           "DIVIDE ( [FOB 12 meses] - [FOB 12 meses anteriores], [FOB 12 meses anteriores] )", "0.0%", U12),
    medida("Ítems 12 meses", "Ítems de despacho del último año móvil.", '''
        VAR Ultimo = [Último mes]
        RETURN
            CALCULATE ( [Ítems], DATESINPERIOD ( Calendario[Fecha], Ultimo, -12, MONTH ) )
        ''', "#,0", U12),
    medida("FOB por ítem", "Valor FOB medio por ítem de despacho, en el último año móvil.",
           "DIVIDE ( [FOB 12 meses], [Ítems 12 meses] )", "#,0", U12),

    # 3. Participaciones
    medida("Peso del origen", "Participación en el FOB del último año móvil entre todos los orígenes. Respeta lo elegido en otros gráficos: con un rubro elegido, es el peso dentro de ese rubro.",
           "DIVIDE ( [FOB 12 meses], CALCULATE ( [FOB 12 meses], REMOVEFILTERS ( Origen ) ) )", "0.0%", PESOS),
    medida("Peso del producto", "Participación en el FOB del último año móvil entre todos los productos. Con un origen elegido, es el peso dentro de ese origen.",
           "DIVIDE ( [FOB 12 meses], CALCULATE ( [FOB 12 meses], REMOVEFILTERS ( Producto ) ) )", "0.0%", PESOS),
    medida("Peso de la vía", "Participación en el FOB del último año móvil entre todas las vías de transporte.",
           "DIVIDE ( [FOB 12 meses], CALCULATE ( [FOB 12 meses], REMOVEFILTERS ( 'Vía' ) ) )", "0.0%", PESOS),
    medida("Peso del origen en el año base", "Participación del origen en el primer año completo de la base (2019).", '''
        VAR Base = YEAR ( CALCULATE ( MIN ( Importaciones[Fecha] ), REMOVEFILTERS () ) )
        VAR Propio = CALCULATE ( [FOB USD], Calendario[Año] = Base )
        VAR Total = CALCULATE ( [FOB USD], Calendario[Año] = Base, REMOVEFILTERS ( Origen ) )
        RETURN
            DIVIDE ( Propio, Total )
        ''', "0.0%", PESOS),
    medida("Cambio de peso", "Puntos porcentuales de participación ganados o perdidos entre el año base y el último año móvil.",
           "( [Peso del origen] - [Peso del origen en el año base] ) * 100", "+0.0;-0.0", PESOS),
    medida("Peso en el año", "Participación del origen en el FOB del año (o del período) que se mira.",
           "DIVIDE ( [FOB USD], CALCULATE ( [FOB USD], REMOVEFILTERS ( Origen ) ) )", "0%", PESOS),

    # 4. Para los gráficos: recortes de ranking hechos con medidas, que siguen a lo elegido en la página
    medida("FOB 12 meses, orígenes principales", "FOB de los 12 orígenes con más valor; vacío para el resto.", '''
        VAR Puesto = RANKX ( ALL ( Origen[País de origen] ), [FOB 12 meses],, DESC )
        RETURN
            IF ( Puesto <= 12, [FOB 12 meses (mil M)] )
        ''', "#,0.0", RANK),
    medida("FOB 12 meses, rubros principales", "FOB de los 7 rubros con más valor en lo elegido; vacío para el resto.", '''
        VAR Puesto = RANKX ( ALL ( Producto[Rubro], Producto[Orden del rubro] ), [FOB 12 meses],, DESC )
        RETURN
            IF ( Puesto <= 7, [FOB 12 meses (mil M)] )
        ''', "#,0.0", RANK),
    medida("Cambio de peso, los que más cambiaron", "Cambio de peso de los 14 orígenes que más ganaron o perdieron; vacío para el resto.", '''
        VAR Cambio = [Cambio de peso]
        VAR Puesto = RANKX ( ALL ( Origen[País de origen] ), ABS ( [Cambio de peso] ),, DESC )
        RETURN
            IF ( Puesto <= 14, Cambio )
        ''', "+0.0;-0.0", RANK),
    medida("Peso en el año, socios principales", "Participación anual de Brasil, China, la Unión Europea y Estados Unidos; vacío para los otros grupos.",
           f"IF ( SELECTEDVALUE ( Origen[Grupo de origen] ) IN {lista_dax(SOCIOS)}, [Peso en el año] )", "0%", RANK),
    medida("Peso del origen, rubros principales", "Peso de cada grupo de origen dentro del rubro, para los 10 rubros con más valor.",
           "IF ( SELECTEDVALUE ( Producto[Orden del rubro] ) <= 10, [Peso del origen] )", "0%", RANK),
    medida("Peso de la vía, por región", "Peso de cada vía dentro de lo que llega de la región. Deja afuera los orígenes sin región.",
           'IF ( SELECTEDVALUE ( Origen[Región] ) <> "Otros", [Peso de la vía] )', "0%", RANK),
    medida("Variación, capítulos grandes", "Variación de los capítulos con más de USD 1.000 millones en el último año móvil; vacío para el resto.",
           "IF ( [FOB 12 meses] >= 1000000000, [Variación] )", "0.0%", RANK),
    medida("FOB por ítem, sin ductos", "FOB medio por ítem de cada vía. Los ductos quedan afuera: unos pocos ítems de gas valen cientos de veces más.",
           '''IF ( SELECTEDVALUE ( 'Vía'[Vía (grupo)] ) <> "Ductos", [FOB por ítem] )''', "#,0", RANK),

    medida("Variación, las que más cambiaron", "Entre los capítulos de más de USD 1.000 millones, los 7 con mayor variación, para arriba o para abajo; vacío para el resto.", '''
        VAR Grandes = FILTER ( ALL ( Producto[Capítulo] ), [FOB 12 meses] >= 1000000000 )
        VAR V = [Variación, capítulos grandes]
        VAR Puesto = RANKX ( Grandes, ABS ( [Variación] ),, DESC )
        RETURN
            IF ( NOT ISBLANK ( V ) && Puesto <= 7, V )
        ''', "0.0%", RANK),
    medida("FOB 12 meses, en el mapa (mil M)", "FOB de los orígenes que son países. Tierra del Fuego y las zonas francas quedan vacíos: no van al mapa.",
           "IF ( NOT ISBLANK ( SELECTEDVALUE ( Origen[País (mapa)] ) ), [FOB 12 meses (mil M)] )", "#,0.0", RANK),
    medida("Peso del origen, en el mapa", "Peso de los orígenes que son países.",
           "IF ( NOT ISBLANK ( SELECTEDVALUE ( Origen[País (mapa)] ) ), [Peso del origen] )", "0.0%", RANK),

    # 4b. Topes de los ejes: el eje termina más allá de la barra más larga, así la etiqueta siempre entra afuera
    medida("Tope de orígenes", "Fin del eje del ranking de orígenes.",
           "1.8 * MAXX ( ALL ( Origen[País de origen] ), [FOB 12 meses (mil M)] )", None, EJES),
    medida("Tope de rubros", "Fin del eje del ranking de rubros.",
           "1.8 * MAXX ( ALL ( Producto[Rubro], Producto[Orden del rubro] ), [FOB 12 meses (mil M)] )", None, EJES),
    medida("Tope de vías", "Fin del eje del ranking de vías.",
           "1.5 * MAXX ( ALL ( 'Vía'[Vía (grupo)], 'Vía'[Orden de la vía] ), [FOB 12 meses (mil M)] )", None, EJES),
    medida("Tope del cambio", "Fin del eje de los que ganaron peso.",
           "1.3 * MAXX ( ALL ( Origen[País de origen] ), [Cambio de peso] )", None, EJES),
    medida("Piso del cambio", "Inicio del eje de los que perdieron peso.",
           "1.7 * MINX ( ALL ( Origen[País de origen] ), [Cambio de peso] )", None, EJES),
    medida("Tope de la variación", "Fin del eje de las subas.",
           "1.3 * MAXX ( ALL ( Producto[Capítulo] ), [Variación, capítulos grandes] )", None, EJES),
    medida("Piso de la variación", "Inicio del eje de las bajas.",
           "1.6 * MINX ( ALL ( Producto[Capítulo] ), [Variación, capítulos grandes] )", None, EJES),
    medida("Tope del FOB por ítem", "Fin del eje del valor por ítem.",
           "1.45 * MAXX ( ALL ( 'Vía'[Vía (grupo)], 'Vía'[Orden de la vía] ), [FOB por ítem, sin ductos] )", None, EJES),

    # 5. Serie mensual
    medida("FOB mensual (mil M)", "Valor FOB en miles de millones de dólares.", "DIVIDE ( [FOB USD], 1000000000 )", "#,0.0", SERIE),
    medida("FOB mensual (M)", "Valor FOB en millones de dólares.", "DIVIDE ( [FOB USD], 1000000 )", "#,0", SERIE),
    medida("Media móvil de 12 meses (mil M)", "Promedio de los últimos 12 meses con datos, hasta el mes que se mira.", '''
        VAR Fin = MAX ( Calendario[Fecha] )
        RETURN
            IF (
                MIN ( Calendario[Fecha] ) <= [Último mes],
                CALCULATE (
                    AVERAGEX ( VALUES ( Calendario[Mes y año] ), [FOB mensual (mil M)] ),
                    DATESINPERIOD ( Calendario[Fecha], Fin, -12, MONTH )
                )
            )
        ''', "#,0.0", SERIE),
    medida("Ítems (miles)", "Ítems de despacho, en miles.", "DIVIDE ( [Ítems], 1000 )", "#,0", SERIE),

    # 6. Método
    medida("Combustibles (mil M)", "Valor FOB del rubro combustibles, que sí está en el informe.",
           'DIVIDE ( CALCULATE ( [FOB USD], Producto[Rubro] = "Combustibles" ), 1000000000 )', "#,0.0", METODO),
    medida("Energía eléctrica declarada (mil M)", "Valor FOB declarado en la posición 2716, que quedó afuera del informe.",
           "DIVIDE ( SUM ( Importaciones[FOB energía eléctrica] ), 1000000000 )", "#,0.0", METODO),

    # 7. Tarjetas
    medida("KPI importado", "Texto de la tarjeta: lo importado en el último año móvil.",
           '"US$ " & FORMAT ( [FOB 12 meses (mil M)], "#,0.0", "es-AR" ) & " mil M"', None, TARJETAS),
    medida("KPI variación", "Texto de la tarjeta: variación contra los 12 meses anteriores, con flecha.", '''
        VAR V = [Variación]
        RETURN
            IF ( V >= 0, "▲ ", "▼ " ) & FORMAT ( ABS ( V ), "0.0%", "es-AR" )
        ''', None, TARJETAS),
    medida("KPI origen", "Texto de la tarjeta: el origen con más FOB y su peso. No cambia al elegir un origen.",
           principal("Origen[País de origen]", "Origen[País de origen]", "Origen"), None, TARJETAS),
    medida("KPI rubro", "Texto de la tarjeta: el rubro con más FOB y su peso. Con un origen elegido, es el principal de ese origen.",
           principal("Producto[Rubro], Producto[Orden del rubro]", "Producto[Rubro]", "Producto"), None, TARJETAS),
    medida("Origen elegido", "Nombre del origen elegido con un clic.",
           'SELECTEDVALUE ( Origen[País de origen], "Todos los orígenes" )', None, TARJETAS),
    medida("Rubro elegido", "Nombre del rubro elegido con un clic.",
           'SELECTEDVALUE ( Producto[Rubro], "Todos los rubros" )', None, TARJETAS),

    # 8. Etiquetas de las barras: valor y peso en un solo texto
    medida("Etiqueta de origen", "Valor en miles de millones y peso del origen.",
           'FORMAT ( [FOB 12 meses (mil M)], "#,0.0", "es-AR" ) & "  ·  " & FORMAT ( [Peso del origen], "0.0%", "es-AR" )', None, ETIQ),
    medida("Etiqueta de rubro", "Valor en miles de millones y peso del rubro.",
           'FORMAT ( [FOB 12 meses (mil M)], "#,0.0", "es-AR" ) & "  ·  " & FORMAT ( [Peso del producto], "0.0%", "es-AR" )', None, ETIQ),
    medida("Etiqueta de vía", "Valor en miles de millones y peso de la vía.",
           'FORMAT ( [FOB 12 meses (mil M)], "#,0.0", "es-AR" ) & "  ·  " & FORMAT ( [Peso de la vía], "0.0%", "es-AR" )', None, ETIQ),
    medida("Etiqueta de cambio", "Cambio de peso con signo.", 'FORMAT ( [Cambio de peso], "+0.0;-0.0", "es-AR" )', None, ETIQ),
    medida("Etiqueta de variación", "Variación con flecha.", '''
        VAR V = [Variación]
        RETURN
            IF ( V >= 0, "▲ ", "▼ " ) & FORMAT ( ABS ( V ), "0.0%", "es-AR" )
        ''', None, ETIQ),
    medida("Etiqueta de FOB por ítem", "FOB medio por ítem, en dólares.", '"US$ " & FORMAT ( [FOB por ítem], "#,0", "es-AR" )', None, ETIQ),
    medida("Etiqueta del último año", "Peso del grupo, solo en el último año: rotula el final de cada línea.", '''
        VAR Peso = [Peso en el año, socios principales]
        RETURN
            IF ( NOT ISBLANK ( Peso ) && SELECTEDVALUE ( Calendario[Año] ) = YEAR ( [Último mes] ), FORMAT ( Peso, "0%", "es-AR" ) )
        ''', None, ETIQ),

    # 9. Colores: un color sigue a su categoría
    medida("Color del grupo", "Color de la marca del grupo de origen.",
           color_por("Origen[Grupo de origen]", d.COLOR_GRUPO, d.GRIS_SERIE), None, COLORES),
    medida("Color de la vía", "Color de la marca de la vía de transporte.",
           color_por("'Vía'[Vía (grupo)]", d.COLOR_VIA, d.GRIS_SERIE), None, COLORES),
    medida("Color del cambio", "Cian si ganó peso, magenta si perdió.",
           f'IF ( [Cambio de peso] >= 0, "{d.CIAN}", "{d.MAGENTA}" )', None, COLORES),
    medida("Color de la variación", "Cian si subió, magenta si bajó.",
           f'IF ( [Variación] >= 0, "{d.CIAN}", "{d.MAGENTA}" )', None, COLORES),
]

T["Medidas"] = "\n".join([
    "/// Tabla contenedora de todas las medidas del modelo.",
    "table Medidas",
    f"\tlineageTag: {tag('tabla', 'Medidas')}",
    "",
    *MEDIDAS,
    "\tpartition Medidas = m",
    "\t\tmode: import",
    "\t\tqueryGroup: Auxiliares",
    "\t\tsource =",
    ind('''
    let
        // Tabla sin filas ni columnas: solo agrupa las medidas del modelo
        Origen = #table(type table [Columna = text], {}),
        SinColumnas = Table.RemoveColumns(Origen, {"Columna"})
    in
        SinColumnas
    ''', 4),
    "", "\tannotation PBI_ResultType = Table", ""])

RELACIONES = [
    ("Importaciones.Fecha", "Calendario.Fecha"),
    ("Importaciones.'País de origen'", "Origen.'País de origen'"),
    ("Importaciones.Capítulo", "Producto.Capítulo"),
    ("Importaciones.'Vía de transporte'", "'Vía'.'Vía de transporte'"),
]
ORDEN_TABLAS = ["Importaciones", "Calendario", "Origen", "Producto", "Vía", "Medidas"]
GRUPOS_DE_CONSULTAS = ["Parámetros", "Fuente", "Hechos", "Dimensiones", "Auxiliares"]


def escribir(p, texto):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(texto, encoding="utf-8", newline="\n")


def escribir_json(p, datos):
    escribir(p, json.dumps(datos, ensure_ascii=False, indent=2) + "\n")


def modelo():
    definicion = SM / "definition"
    if definicion.exists():
        shutil.rmtree(definicion)
    escribir_json(SM / "definition.pbism", {"version": "4.2", "settings": {}})
    escribir_json(SM / ".platform", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "SemanticModel", "displayName": NOMBRE},
        "config": {"version": "2.0", "logicalId": tag("platform", "model")}})
    escribir_json(SM / ".pbi" / "editorSettings.json", {
        "version": "1.0", "showHiddenFields": True, "autodetectRelationships": False, "parallelQueryLoading": True,
        "typeDetectionEnabled": False, "relationshipImportEnabled": False, "shouldNotifyUserOfNameConflictResolution": True})
    escribir(definicion / "database.tmdl", "database\n\tcompatibilityLevel: 1606\n\n")
    lineas = ["model Model", "\tculture: es-ES", "\tdefaultPowerBIDataSourceVersion: powerBI_V3", "\tsourceQueryCulture: es-AR",
              "\tdataAccessOptions", "\t\tlegacyRedirects", "\t\treturnErrorValuesAsNull", ""]
    for i, g in enumerate(GRUPOS_DE_CONSULTAS):
        lineas += [f"queryGroup {q(g)}", "", f"\tannotation PBI_QueryGroupOrder = {i}", ""]
    orden = [e[0] for e in EXPRESIONES] + ORDEN_TABLAS
    lineas += [f"annotation PBI_QueryOrder = {json.dumps(orden, ensure_ascii=False)}", "",
               "annotation __PBI_TimeIntelligenceEnabled = 0", "", 'annotation PBI_ProTooling = ["DevMode"]', ""]
    lineas += [f"ref table {q(t)}" for t in ORDEN_TABLAS] + ["", "ref cultureInfo es-ES", ""]
    escribir(definicion / "model.tmdl", "\n".join(lineas))
    escribir(definicion / "cultures" / "es-ES.tmdl",
             'cultureInfo es-ES\n\n\tlinguisticMetadata =\n\t\t\t{\n\t\t\t  "Version": "1.0.0",\n\t\t\t  "Language": "en-US"\n\t\t\t}\n\t\tcontentType: json\n\n')
    escribir(definicion / "expressions.tmdl", "\n".join(expresion(*e) for e in EXPRESIONES))
    rel = []
    for desde, hasta in RELACIONES:
        rel += [f"relationship {tag('rel', desde, hasta)}", f"\tfromColumn: {desde}", f"\ttoColumn: {hasta}", ""]
    escribir(definicion / "relationships.tmdl", "\n".join(rel))
    for nombre, texto in T.items():
        escribir(definicion / "tables" / f"{nombre}.tmdl", texto)
    print(f"modelo: {len(T)} tablas, {len(MEDIDAS)} medidas, {len(RELACIONES)} relaciones")


# ══════════════════════════════════════════════════════════════════════════════
# INFORME
# ══════════════════════════════════════════════════════════════════════════════
TINTA, TINTA2, TENUE = d.TINTA, d.SECUNDARIO, d.TENUE
V_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.14.0/schema.json"
TEMA_NOMBRE = "GlobalAIze-Oscuro.json"


# ── Expresiones de formato ─────────────────────────────────────────────────────
def lit(v):
    if isinstance(v, bool):
        s = "true" if v else "false"
    elif isinstance(v, int):
        s = f"{v}L"
    elif isinstance(v, float):
        s = f"{v:g}D"
    else:
        s = "'" + str(v).replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": s}}}


def color(h):
    return {"solid": {"color": lit(h)}}


def props(**kw):
    """Propiedades de una tarjeta de formato: los colores van con prefijo c_ y las expresiones ya armadas, con x_."""
    out = {}
    for k, v in kw.items():
        if k.startswith("c_"):
            out[k[2:]] = color(v)
        elif k.startswith("x_"):
            out[k[2:]] = v
        else:
            out[k] = lit(v)
    return out


def card(sel=None, **kw):
    e = {"properties": props(**kw)}
    if sel is not None:
        e["selector"] = sel
    return e


def col(tabla, campo):
    return {"Column": {"Expression": {"SourceRef": {"Entity": tabla}}, "Property": campo}}


def med(nombre):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": "Medidas"}}, "Property": nombre}}


def p_col(tabla, campo, activo=None):
    e = {"field": col(tabla, campo), "queryRef": f"{tabla}.{campo}", "nativeQueryRef": campo}
    if activo is not None:
        e["active"] = activo
    return e


def p_med(nombre):
    return {"field": med(nombre), "queryRef": f"Medidas.{nombre}", "nativeQueryRef": nombre}


def orden_por(campo, sentido="Descending"):
    return {"sort": [{"field": campo, "direction": sentido}], "isDefaultSort": True}


def color_de_medida(nombre):
    """Formato condicional "por valor de campo": la medida devuelve el color."""
    return {"solid": {"color": {"expr": med(nombre)}}}


def degrade(nombre, colores, vacios="noColor"):
    """Formato condicional con degradé nativo: del valor más bajo al más alto."""
    paradas = ["min", "max"] if len(colores) == 2 else ["min", "mid", "max"]
    regla = {p: {"color": {"Literal": {"Value": f"'{c}'"}}} for p, c in zip(paradas, colores)}
    regla["nullColoringStrategy"] = {"strategy": {"Literal": {"Value": f"'{vacios}'"}}}
    tipo = "linearGradient2" if len(colores) == 2 else "linearGradient3"
    return {"solid": {"color": {"expr": {"FillRule": {"Input": med(nombre), "FillRule": {tipo: regla}}}}}}


def de_valor(tabla, campo, valor):
    """Selector de una categoría o una serie puntual, para darle su color."""
    return {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": col(tabla, campo),
                                                 "Right": {"Literal": {"Value": "'" + valor.replace("'", "''") + "'"}}}}}]}


# Power BI escribe el texto de adentro del mapa de árbol con el color de fondo del tema, que acá es oscuro: el degradé va en tonos claros
ESCALA_DEL_ARBOL = ["#2A7FAB", "#3FC3EE"]
CADA_PUNTO = {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}
CADA_ETIQUETA = {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "highlightMatching": 1}
# Sin marco propio: el panel de vidrio, el título y el borde ya están en la imagen de fondo de la página
SIN_MARCO = dict(background=[card(show=False)], border=[card(show=False)], dropShadow=[card(show=False)], title=[card(show=False)],
                 visualHeader=[card(show=False)], padding=[card(top=0.0, bottom=0.0, left=0.0, right=0.0)])
EJE_X = dict(showAxisTitle=False, fontSize=8.0, c_labelColor=TENUE, gridlineShow=False)
EJE_Y = dict(showAxisTitle=False, fontSize=8.0, c_labelColor=TENUE, gridlineShow=True, c_gridlineColor=d.GRILLA)


def visual(nombre, tipo, rect, z, query=None, objects=None, vco=None, extra=None):
    x, y, w, h = rect
    v = {"visualType": tipo}
    if query:
        v["query"] = query
    if objects:
        v["objects"] = objects
    v["visualContainerObjects"] = dict(SIN_MARCO, **(vco or {}))
    v["drillFilterOtherVisuals"] = True
    contenedor = {"$schema": V_SCHEMA, "name": nombre, "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z}, "visual": v}
    contenedor.update(extra or {})
    return contenedor


def consulta(**roles):
    """queryState a partir de roles: Category=[...], Y=[...]."""
    return {"queryState": {rol: {"projections": campos} for rol, campos in roles.items()}}


# ── Piezas ─────────────────────────────────────────────────────────────────────
def panel_de(hoja):
    for pag in d.PAGINAS:
        for p in pag["paneles"]:
            if p["hoja"] == hoja:
                return p
    raise KeyError(hoja)


def zona(hoja, dx=0, dy=0, dw=0, dh=0):
    """El mismo rectángulo que ocupa la hoja de Tableau dentro de su panel."""
    x, y, w, h = d.zona_de(panel_de(hoja))
    return (x + dx, y + dy, w + dw, h + dh)


def tarjeta(nombre, hoja, medida_, z, pt=20.0):
    """Tarjeta de una cifra: el rótulo y la nota están en el fondo; acá va solo el valor. La tarjeta de Power BI lo centra."""
    x, y, w, h = panel_de(hoja)["rect"]
    return visual(nombre, "card", (x + 8, y + 25, w - 16, 44), z, consulta(Values=[p_med(medida_)]),
                  dict(labels=[card(fontSize=pt, c_color=TINTA)], categoryLabels=[card(show=False)], wordWrap=[card(show=False)]))


def elegido(nombre, hoja, medida_, z):
    """El nombre de lo elegido con un clic, arriba a la derecha del panel."""
    x, y, w, _ = panel_de(hoja)["rect"]
    return visual(nombre, "card", (x + w - 236, y + 6, 224, 30), z, consulta(Values=[p_med(medida_)]),
                  dict(labels=[card(fontSize=10.0, c_color=TINTA, fontFamily="Segoe UI")], categoryLabels=[card(show=False)],
                       wordWrap=[card(show=False)]))


def barras(nombre, hoja, z, tabla, campo, medida_, etiqueta, *, color_medida=None, color_fijo=None, margen=40, pt=9.0,
           tope=None, piso=None, ajuste=(0, 0, 0, 0)):
    """Barras horizontales ordenadas, con una etiqueta de texto armada por una medida."""
    punto = [card(CADA_PUNTO, x_fill=color_de_medida(color_medida))] if color_medida else [card({"metadata": f"Medidas.{medida_}"}, c_fill=color_fijo)]
    q_ = consulta(Category=[p_col(tabla, campo, activo=True)], Y=[p_med(medida_)])
    q_["sortDefinition"] = orden_por(med(medida_))
    eje = dict(show=False, showAxisTitle=False, gridlineShow=False)
    if tope:
        eje["x_end"] = {"expr": med(tope)}      # el fin del eje lo da una medida: sigue a lo que se elija en la página
    if piso:
        eje["x_start"] = {"expr": med(piso)}
    return visual(nombre, "clusteredBarChart", zona(hoja, *ajuste), z, q_, dict(
        labels=[card(show=True, fontSize=pt, c_color=TINTA, labelPosition="OutsideEnd"),
                card(CADA_ETIQUETA, x_dynamicLabelValue={"expr": med(etiqueta)})],
        categoryAxis=[card(show=True, showAxisTitle=False, fontSize=pt, c_labelColor=TINTA, maxMarginFactor=margen, innerPadding=28,
                           preferredCategoryWidth=10.0, concatenateLabels=False)],
        valueAxis=[card(**eje)],
        legend=[card(show=False)], dataPoint=punto))


def area_mensual(nombre, hoja, z, medida_, tono):
    """Área mensual: se filtra sola con lo que se elija en la página."""
    return visual(nombre, "areaChart", zona(hoja), z, consulta(Category=[p_col("Calendario", "Mes y año", activo=True)], Y=[p_med(medida_)]), dict(
        categoryAxis=[card(axisType="Scalar", **EJE_X)], valueAxis=[card(start=0.0, labelDisplayUnits=1, **EJE_Y)], legend=[card(show=False)],
        dataPoint=[card({"metadata": f"Medidas.{medida_}"}, c_fill=tono)],
        lineStyles=[card(strokeWidth=1.0)]))


def matriz(nombre, hoja, z, filas, columnas, medida_, ancho_filas, ancho_columna, pt_encabezado=8.0, relleno=3.0):
    """Matriz de calor: el degradé es formato condicional nativo sobre la medida."""
    sel = {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": f"Medidas.{medida_}"}
    return visual(nombre, "pivotTable", zona(hoja), z,
                  consulta(Rows=[p_col(*filas, activo=True)], Columns=[p_col(*columnas, activo=True)], Values=[p_med(medida_)]), dict(
                      values=[card(fontSize=9.0, c_fontColorPrimary=TINTA, c_fontColorSecondary=TINTA),
                              card(sel, x_backColor=degrade(medida_, d.ESCALA_CON_TEXTO))],
                      columnHeaders=[card(fontSize=pt_encabezado, alignment="Center", wordWrap=True, c_fontColor=TINTA, autoSizeColumnWidth=False,
                                          fontFamily="Segoe UI")],
                      rowHeaders=[card(fontSize=9.0, c_fontColor=TINTA, showExpandCollapseButtons=False)],
                      subTotals=[card(rowSubtotals=False, columnSubtotals=False)],
                      grid=[card(gridVertical=False, gridHorizontal=False, rowPadding=relleno)],
                      columnWidth=[card({"metadata": f"{filas[0]}.{filas[1]}"}, value=float(ancho_filas)),
                                   card({"metadata": f"Medidas.{medida_}"}, value=float(ancho_columna))]))


def sin_vacios(nombre, tabla, campo):
    """Filtro de visual: deja afuera las filas donde el campo está vacío."""
    return {"filterConfig": {"filters": [{
        "name": nombre, "field": col(tabla, campo), "type": "Advanced", "howCreated": "User", "isLockedInViewMode": True,
        "filter": {"Version": 2, "From": [{"Name": "t", "Entity": tabla, "Type": 0}],
                   "Where": [{"Condition": {"Not": {"Expression": {"Comparison": {
                       "ComparisonKind": 0,
                       "Left": {"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": campo}},
                       "Right": {"Literal": {"Value": "null"}}}}}}}]}}]}}


def navegacion(pagina_actual):
    """Botones transparentes sobre los nombres de página que ya están dibujados en el fondo."""
    vs = []
    for i, (pag, rect) in enumerate(zip(d.PAGINAS, d.NAV)):
        if pag["nombre"] == pagina_actual:
            continue
        vs.append(visual(f"nav-{pag['id']}", "actionButton", rect, 5000 + i, objects=dict(
            icon=[card(show=False)], fill=[card(show=False)], outline=[card(show=False)], text=[card(show=False)]),
            vco=dict(general=[card(altText=f"Ir a {pag['nombre']}")],
                     visualLink=[card(show=True, type="PageNavigation", navigationSection=pag["id"])])))
    return vs


# ── Páginas: los mismos paneles que en Tableau, cada uno con el visual que mejor lo resuelve en Power BI ───────
def pagina_panorama():
    fob, media = "FOB mensual (mil M)", "Media móvil de 12 meses (mil M)"
    hitos = [card({"id": str(n)}, show=True, displayName=nombre, x_value={"expr": {"Literal": {"Value": f"datetime'{fecha}T00:00:00'"}}},
                  c_lineColor=d.REFERENCIA, style="dashed", width=1.0, transparency=0.0, position="back", dataLabelShow=True,
                  dataLabelText="Name", c_dataLabelColor=TINTA2, dataLabelHorizontalPosition="right", dataLabelVerticalPosition="above")
             for n, (fecha, nombre, _) in enumerate(d.HITOS)]
    vs = [
        tarjeta("kpi-importado", "KPI importado", "KPI importado", 1000),
        tarjeta("kpi-variacion", "KPI variación", "KPI variación", 1010),
        tarjeta("kpi-origen", "KPI origen", "KPI origen", 1020, pt=13.0),
        tarjeta("kpi-rubro", "KPI rubro", "KPI rubro", 1030, pt=13.0),
        # Gráfico de áreas con dos series: la del mes conserva la sombra y a la media móvil se le apaga, así queda como línea
        visual("evolucion", "areaChart", zona("Evolución mensual"), 1100,
               consulta(Category=[p_col("Calendario", "Mes y año", activo=True)], Y=[p_med(fob), p_med(media)]), dict(
                   categoryAxis=[card(axisType="Scalar", **EJE_X)], valueAxis=[card(start=0.0, **EJE_Y)], legend=[card(show=False)],
                   dataPoint=[card({"metadata": f"Medidas.{fob}"}, c_fill=d.CIAN), card({"metadata": f"Medidas.{media}"}, c_fill=TINTA)],
                   lineStyles=[card({"metadata": f"Medidas.{fob}"}, areaShow=True, strokeWidth=1.0),
                               card({"metadata": f"Medidas.{media}"}, areaShow=False, strokeWidth=3.0)],
                   xAxisReferenceLine=hitos)),
        barras("origenes", "Principales orígenes", 1200, "Origen", "País de origen", "FOB 12 meses, orígenes principales",
               "Etiqueta de origen", color_medida="Color del grupo", margen=55, tope="Tope de orígenes"),
        barras("rubros", "Principales rubros", 1300, "Producto", "Rubro", "FOB 12 meses, rubros principales",
               "Etiqueta de rubro", color_fijo=d.CIAN, margen=50, tope="Tope de rubros"),
        barras("vias", "Vías de transporte", 1400, "Vía", "Vía (grupo)", "FOB 12 meses (mil M)", "Etiqueta de vía",
               color_medida="Color de la vía", tope="Tope de vías"),
    ]
    return dict(id="panorama", nombre="Panorama", visuals=vs)


def pagina_origenes():
    peso = "Peso en el año, socios principales"
    q_lineas = consulta(Category=[p_col("Calendario", "Año", activo=True)], Series=[p_col("Origen", "Grupo de origen")], Y=[p_med(peso)])
    q_lineas["sortDefinition"] = {"sort": [{"field": col("Calendario", "Año"), "direction": "Ascending"}], "isDefaultSort": False}
    vs = [
        # Mapa coroplético: el degradé es formato condicional sobre la medida, no una paleta de la hoja
        visual("mapa", "filledMap", zona("Mapa de orígenes"), 1000,
               consulta(Category=[p_col("Origen", "País (mapa)", activo=True)],
                        Tooltips=[p_med("FOB 12 meses, en el mapa (mil M)"), p_med("Peso del origen, en el mapa")]), dict(
                   dataPoint=[card(CADA_PUNTO, x_fill=degrade("FOB 12 meses, en el mapa (mil M)", d.ESCALA_CIAN, vacios="asZero"))],
                   mapStyles=[card(mapTheme="canvasDark", showLabels=False)],
                   mapControls=[card(autoZoom=True, showZoomButtons=False, showLassoButton=False)],
                   legend=[card(show=False)]),
               # Tierra del Fuego y las zonas francas no son países: fuera del mapa
               extra=sin_vacios("fSoloPaises", "Origen", "País (mapa)")),
        barras("ganadores", "Ganadores y perdedores", 1100, "Origen", "País de origen", "Cambio de peso, los que más cambiaron",
               "Etiqueta de cambio", color_medida="Color del cambio", margen=45, tope="Tope del cambio", piso="Piso del cambio",
               ajuste=(0, -8, 0, 16)),
        visual("grupos", "lineChart", zona("Peso de los grupos"), 1200, q_lineas, dict(
            categoryAxis=[card(axisType="Categorical", **EJE_X)], valueAxis=[card(start=0.05, **EJE_Y)], legend=[card(show=False)],
            dataPoint=[card(de_valor("Origen", "Grupo de origen", g), c_fill=d.COLOR_GRUPO[g]) for g in SOCIOS],
            lineStyles=[card(strokeWidth=3.0, showMarker=False)],
            labels=[card(show=True, fontSize=8.0, c_color=TINTA), card(CADA_ETIQUETA, x_dynamicLabelValue={"expr": med("Etiqueta del último año")})])),
        area_mensual("evolucion-origen", "Evolución del origen", 1300, "FOB mensual (M)", d.CIAN),
        elegido("origen-elegido", "Evolución del origen", "Origen elegido", 1400),
    ]
    return dict(id="origenes", nombre="Orígenes", visuals=vs)


def pagina_productos():
    vs = [
        # Mapa de árbol por capítulo, con el tamaño y el tono según el peso
        visual("productos", "treemap", zona("Mapa de productos"), 1000,
               consulta(Group=[p_col("Producto", "Capítulo", activo=True)], Values=[p_med("Peso del producto")],
                        Tooltips=[p_med("FOB 12 meses (mil M)")]), dict(
                   dataPoint=[card(CADA_PUNTO, x_fill=degrade("Peso del producto", ESCALA_DEL_ARBOL))],
                   categoryLabels=[card(show=True, fontSize=9.0)], labels=[card(show=True, fontSize=8.0, labelPrecision=1)],
                   legend=[card(show=False)])),
        matriz("rubro-por-origen", "Rubro por origen", 1100, ("Producto", "Rubro"), ("Origen", "Grupo de origen"),
               "Peso del origen, rubros principales", 212, 62, relleno=2.0),
        # Power BI no baja de unos 20 píxeles por categoría: en vez de los once capítulos, van los siete que más cambiaron
        barras("subas-y-bajas", "Subas y bajas", 1200, "Producto", "Capítulo", "Variación, las que más cambiaron",
               "Etiqueta de variación", color_medida="Color de la variación", margen=40, tope="Tope de la variación",
               piso="Piso de la variación", ajuste=(0, -8, 0, 16)),
        area_mensual("evolucion-rubro", "Evolución del rubro", 1300, "FOB mensual (M)", d.CIAN),
        elegido("rubro-elegido", "Evolución del rubro", "Rubro elegido", 1400),
    ]
    return dict(id="productos", nombre="Productos", visuals=vs)


def pagina_logistica():
    q_vias = consulta(Category=[p_col("Calendario", "Año", activo=True)], Series=[p_col("Vía", "Vía (grupo)")], Y=[p_med("FOB USD")])
    q_vias["sortDefinition"] = {"sort": [{"field": col("Calendario", "Año"), "direction": "Ascending"}], "isDefaultSort": False}
    vs = [
        # Columnas apiladas al 100 %: el peso de cada vía lo calcula el visual, sin medida
        visual("vias-por-anio", "hundredPercentStackedColumnChart", zona("Vías por año"), 1000, q_vias, dict(
            categoryAxis=[card(**EJE_X)], valueAxis=[card(show=False, gridlineShow=False)], legend=[card(show=False)],
            # En las columnas al 100 % el porcentaje es el "detalle" de la etiqueta, con color y tamaño propios
            labels=[card(show=True, fontSize=9.0, c_color="#FFFFFF", c_detailColor="#FFFFFF", detailFontSize=9.0, labelPrecision=0,
                         detailLabelPrecision=0, labelPosition="InsideCenter")],
            layout=[card(seriesOrderReversed=True)],
            dataPoint=[card(de_valor("Vía", "Vía (grupo)", v), c_fill=c) for v, c in d.COLOR_VIA.items()])),
        matriz("region-por-via", "Región por vía", 1100, ("Origen", "Región"), ("Vía", "Vía (grupo)"), "Peso de la vía, por región", 150, 86,
               pt_encabezado=8.0, relleno=0.0),
        matriz("calendario", "Calendario", 1200, ("Calendario", "Año"), ("Calendario", "Mes"), "FOB mensual (mil M)", 56, 60,
               pt_encabezado=9.0, relleno=2.0),
        barras("valor-por-item", "Valor por ítem", 1300, "Vía", "Vía (grupo)", "FOB por ítem, sin ductos", "Etiqueta de FOB por ítem",
               color_medida="Color de la vía", margen=45, tope="Tope del FOB por ítem"),
    ]
    return dict(id="logistica", nombre="Logística", visuals=vs)


def pagina_metodo():
    comb, elec = "Combustibles (mil M)", "Energía eléctrica declarada (mil M)"
    q_energia = consulta(Category=[p_col("Calendario", "Año", activo=True)], Y=[p_med(comb)], Y2=[p_med(elec)])
    q_energia["sortDefinition"] = {"sort": [{"field": col("Calendario", "Año"), "direction": "Ascending"}], "isDefaultSort": False}
    vs = [
        # Columnas y línea en un solo visual, con el eje secundario apagado para que compartan escala
        visual("energia", "lineClusteredColumnComboChart", zona("Energía eléctrica"), 1000, q_energia, dict(
            categoryAxis=[card(**EJE_X)], valueAxis=[card(show=False, secShow=False, gridlineShow=False)], legend=[card(show=False)],
            dataPoint=[card({"metadata": f"Medidas.{comb}"}, c_fill=d.CIAN), card({"metadata": f"Medidas.{elec}"}, c_fill=d.MAGENTA)],
            lineStyles=[card(strokeWidth=3.0, showMarker=True)],
            labels=[card(show=True, fontSize=8.0, c_color=TINTA)])),
        area_mensual("cobertura", "Cobertura", 1100, "Ítems (miles)", d.VERDE_AZULADO),
    ]
    return dict(id="metodo", nombre="Método", visuals=vs)


# ── Fondos: los mismos de Tableau, con el texto de método que corresponde a Power BI ────────────────────────
# Donde Power BI resuelve un panel de otra manera, el texto del fondo lo dice
CONTEXTOS = {
    "Subas y bajas": f"Capítulos de más de USD 1.000 M: los 7 que más cambiaron, {d.VENTANA} contra los 12 meses anteriores",
}


def fondos_de_pagina(carpeta):
    original = d.texto_del_metodo
    paginas = copy.deepcopy(d.PAGINAS)
    for pag in paginas:
        for panel in pag["paneles"]:
            panel["contexto"] = CONTEXTOS.get(panel["hoja"], panel["contexto"])
            panel["centrado"] = panel["tipo"] == "kpi"      # la tarjeta de Power BI centra el valor: el rótulo y la nota lo acompañan

    def para_power_bi():
        cambio = ("El tablero se genera desde código: datos, hojas y diseño.", "El informe se genera desde código: modelo, medidas y páginas.")
        return [(rotulo, texto.replace(*cambio)) for rotulo, texto in original()]

    d.texto_del_metodo = para_power_bi
    try:
        for pag in paginas:
            fondos.pagina(pag).save(carpeta / f"pagina-{pag['id']}.png", optimize=True)
    finally:
        d.texto_del_metodo = original


def informe():
    if RP.exists():
        shutil.rmtree(RP)
    definicion, recursos = RP / "definition", RP / "StaticResources"
    escribir_json(RP / "definition.pbir", {"version": "4.0", "datasetReference": {"byPath": {"path": f"../{NOMBRE}.SemanticModel"}}})
    escribir_json(RP / ".platform", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "Report", "displayName": NOMBRE},
        "config": {"version": "2.0", "logicalId": tag("platform", "report")}})
    escribir_json(AQUI / f"{NOMBRE}.pbip", {"version": "1.0", "artifacts": [{"report": {"path": f"{NOMBRE}.Report"}}],
                                             "settings": {"enableAutoRecovery": True}})
    escribir_json(definicion / "version.json", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})

    (recursos / "SharedResources" / "BaseThemes").mkdir(parents=True, exist_ok=True)
    registrados = recursos / "RegisteredResources"
    registrados.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(TEMA_BASE, recursos / "SharedResources" / "BaseThemes" / "CY25SU12.json")
    shutil.copyfile(TEMA, registrados / TEMA_NOMBRE)
    fondos_de_pagina(registrados)

    paginas = [pagina_panorama(), pagina_origenes(), pagina_productos(), pagina_logistica(), pagina_metodo()]
    version = {"visual": "2.5.0", "report": "3.1.0", "page": "2.3.0"}
    escribir_json(definicion / "report.json", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.3.0/schema.json",
        "themeCollection": {"baseTheme": {"name": "CY25SU12", "reportVersionAtImport": version, "type": "SharedResources"},
                            "customTheme": {"name": TEMA_NOMBRE, "reportVersionAtImport": version, "type": "RegisteredResources"}},
        "objects": {"section": [card(verticalAlignment="Top")], "outspacePane": [card(expanded=False, visible=False)]},
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources", "items": [{"name": "CY25SU12", "path": "BaseThemes/CY25SU12.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources", "items": [
                {"name": TEMA_NOMBRE, "path": TEMA_NOMBRE, "type": "CustomTheme"},
                *[{"name": f"pagina-{p['id']}.png", "path": f"pagina-{p['id']}.png", "type": "Image"} for p in paginas]]}],
        # Un clic en un visual filtra los demás (por defecto solo los resalta): es lo que hace el tablero de Tableau con sus acciones
        "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized", "defaultDrillFilterOtherVisuals": True,
                     "defaultFilterActionIsDataFilter": True, "allowChangeFilterTypes": True, "useEnhancedTooltips": True,
                     "useDefaultAggregateDisplayName": True}})

    for pag in paginas:
        imagen = f"pagina-{pag['id']}.png"
        fondo = {"image": {"name": lit(imagen), "scaling": lit("Fit"),
                           "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": imagen}}}}}
        escribir_json(definicion / "pages" / pag["id"] / "page.json", {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
            "name": pag["id"], "displayName": pag["nombre"], "displayOption": "FitToPage", "height": d.ALTO, "width": d.ANCHO,
            "objects": {"background": [{"properties": dict(props(transparency=0.0), color=color(d.PAGINA), image=fondo)}],
                        "outspace": [card(c_color=d.PAGINA, transparency=0.0)]}})
        visuales = pag["visuals"] + navegacion(pag["nombre"])
        nombres = [v["name"] for v in visuales]
        assert len(nombres) == len(set(nombres)), f"nombres repetidos en {pag['id']}"
        for v in visuales:
            escribir_json(definicion / "pages" / pag["id"] / "visuals" / v["name"] / "visual.json", v)
    escribir_json(definicion / "pages" / "pages.json", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
        "pageOrder": [p["id"] for p in paginas], "activePageName": paginas[0]["id"]})
    print("informe:", ", ".join(f"{p['nombre']} ({len(p['visuals'])})" for p in paginas))


def main():
    if not (TAB / "importaciones_argentina.parquet").exists():
        print("Falta tableau/importaciones_argentina.parquet: corré antes python tableau/preparar_datos.py", file=sys.stderr)
    modelo()
    informe()
    print(f"Listo: {AQUI / (NOMBRE + '.pbip')}")


if __name__ == "__main__":
    main()
