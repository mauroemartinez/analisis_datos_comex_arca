"""Las consultas del tablero: cada panel es una consulta SQL sobre una sola tabla, corrida con DuckDB.

La tabla `importaciones` tiene una fila por mes, capítulo, país de origen y vía de transporte, con el valor FOB y la
cantidad de ítems. Al cargarla se le suman dos columnas que marcan las ventanas de tiempo, ancladas al último mes con datos:
`u12` (los últimos 12 meses) y `p12` (los 12 anteriores).

Los filtros de la página (origen y rubro) entran como parámetros. Una consulta que compara orígenes no se filtra por
origen, y una que compara rubros no se filtra por rubro: así el peso de cada uno se calcula contra el total que corresponde
y el gráfico puede resaltar lo elegido en vez de quedarse con una sola barra.

Este módulo no sabe nada de Streamlit: se puede usar y probar solo.
"""

from __future__ import annotations

import re
import textwrap
from dataclasses import dataclass
from pathlib import Path

import duckdb
import pandas as pd

DATOS = Path(__file__).resolve().parent / "datos" / "importaciones.parquet"
SOCIOS = ["Brasil", "China", "Unión Europea", "Estados Unidos"]
VIAS = ["Marítima", "Camión", "Aérea", "Ductos", "Otras y sin informar"]


@dataclass(frozen=True)
class Filtros:
    """Lo elegido en la página. None es "todo"."""
    origen: str | None = None
    rubro: str | None = None

    def condiciones(self, sin: tuple[str, ...] = ()) -> list[str]:
        return [f"{campo} = ${campo}" for campo in ("origen", "rubro") if getattr(self, campo) and campo not in sin]

    def parametros(self) -> dict:
        return {campo: getattr(self, campo) for campo in ("origen", "rubro") if getattr(self, campo)}


@dataclass(frozen=True)
class Resultado:
    """Lo que devuelve una consulta: el SQL tal como se corrió (con los parámetros ya escritos) y sus filas."""
    sql: str
    datos: pd.DataFrame


def conectar(ruta: Path = DATOS) -> duckdb.DuckDBPyConnection:
    """Carga el resumen en memoria y marca las dos ventanas de 12 meses."""
    con = duckdb.connect()
    con.execute(f"""
        CREATE TABLE importaciones AS
        WITH ancla AS (SELECT max(fecha) AS ultimo FROM read_parquet('{ruta.as_posix()}'))
        SELECT r.*,
               r.fecha > ancla.ultimo - INTERVAL 12 MONTH AS u12,
               r.fecha > ancla.ultimo - INTERVAL 24 MONTH AND r.fecha <= ancla.ultimo - INTERVAL 12 MONTH AS p12
        FROM read_parquet('{ruta.as_posix()}') AS r, ancla""")
    return con


def _literal(valor) -> str:
    if isinstance(valor, (list, tuple)):
        return "[" + ", ".join(_literal(v) for v in valor) + "]"
    if isinstance(valor, str):
        return "'" + valor.replace("'", "''") + "'"
    return str(valor)


def _donde(*condiciones: str) -> str:
    activas = [c for c in condiciones if c]
    return "WHERE " + " AND ".join(activas) if activas else ""


def _correr(con: duckdb.DuckDBPyConnection, sql: str, parametros: dict | None = None) -> Resultado:
    sql = "\n".join(linea for linea in textwrap.dedent(sql).strip("\n").split("\n") if linea.strip())
    usados = {k: v for k, v in (parametros or {}).items() if re.search(rf"\${k}\b", sql)}
    datos = con.execute(sql, usados).df() if usados else con.execute(sql).df()
    return Resultado(re.sub(r"\$(\w+)", lambda m: _literal(usados[m.group(1)]), sql), datos)


# ── Lo que no depende de los filtros ───────────────────────────────────────────
def metadatos(con: duckdb.DuckDBPyConnection) -> dict:
    """Fechas de la base y las listas de los filtros, ordenadas por lo importado en los últimos 12 meses."""
    primero, ultimo, filas = con.execute("SELECT min(fecha), max(fecha), count(*) FROM importaciones").fetchone()
    origenes = con.execute("""
        SELECT origen, any_value(origen_en) AS origen_en
        FROM importaciones WHERE u12 GROUP BY origen HAVING sum(fob_usd) > 0 ORDER BY sum(fob_usd) DESC""").fetchall()
    rubros = [r[0] for r in con.execute("""
        SELECT rubro FROM importaciones WHERE u12 GROUP BY rubro HAVING sum(fob_usd) > 0 ORDER BY sum(fob_usd) DESC""").fetchall()]
    capitulos = dict(con.execute("SELECT capitulo, min(n_capitulo) FROM importaciones GROUP BY capitulo").fetchall())
    return {"primero": primero, "ultimo": ultimo, "filas": filas, "origenes": [o[0] for o in origenes],
            "origen_en": {o: en for o, en in origenes if en}, "rubros": rubros, "capitulos": capitulos}


def energia(con, f: Filtros | None = None) -> Resultado:
    """Combustibles (en el tablero) contra la energía eléctrica declarada (excluida), por año."""
    return _correr(con, """
        SELECT year(fecha) AS anio,
               sum(fob_usd) FILTER (WHERE rubro = 'Combustibles') / 1e9 AS combustibles_mil_m,
               sum(fob_electrica) / 1e9 AS energia_electrica_mil_m
        FROM importaciones
        GROUP BY anio
        ORDER BY anio""")


def cobertura(con, f: Filtros | None = None) -> Resultado:
    """Ítems de despacho por mes: muestra que la base no tiene huecos."""
    return _correr(con, """
        SELECT fecha, sum(items) / 1e3 AS items_miles
        FROM importaciones
        GROUP BY fecha
        ORDER BY fecha""")


# ── Las que siguen a los filtros ───────────────────────────────────────────────
def totales(con, f: Filtros) -> Resultado:
    """Lo importado en los últimos 12 meses y en los 12 anteriores."""
    return _correr(con, f"""
        SELECT sum(fob_usd) FILTER (WHERE u12) AS fob_12m,
               sum(fob_usd) FILTER (WHERE p12) AS fob_12m_anteriores
        FROM importaciones
        {_donde(*f.condiciones())}""", f.parametros())


def ranking(con, f: Filtros, por: str) -> Resultado:
    """FOB y peso de cada origen, rubro o vía en los últimos 12 meses. No se filtra por la dimensión que compara."""
    campos = f"{por}, any_value(grupo) AS grupo, any_value(iso3) AS iso3," if por == "origen" else f"{por},"
    return _correr(con, f"""
        SELECT {campos}
               sum(fob_usd) / 1e9 AS fob_mil_m,
               sum(fob_usd) / sum(sum(fob_usd)) OVER () AS peso
        FROM importaciones
        {_donde("u12", *f.condiciones(sin=(por,)))}
        GROUP BY {por}
        HAVING sum(fob_usd) > 0
        ORDER BY fob_mil_m DESC""", f.parametros())


def mensual(con, f: Filtros) -> Resultado:
    """FOB por mes y su media móvil de 12 meses. Los meses sin importaciones cuentan como cero."""
    return _correr(con, f"""
        WITH meses AS (SELECT DISTINCT fecha FROM importaciones),
             serie AS (
                 SELECT fecha, sum(fob_usd) AS fob
                 FROM importaciones
                 {_donde(*f.condiciones())}
                 GROUP BY fecha)
        SELECT fecha,
               coalesce(fob, 0) / 1e9 AS fob_mil_m,
               avg(coalesce(fob, 0) / 1e9) OVER (ORDER BY fecha ROWS BETWEEN 11 PRECEDING AND CURRENT ROW) AS media_movil_12m
        FROM meses LEFT JOIN serie USING (fecha)
        ORDER BY fecha""", f.parametros())


def cambio_de_peso(con, f: Filtros, base: int) -> Resultado:
    """Los 14 orígenes que más peso ganaron o perdieron entre el año base y los últimos 12 meses, en puntos."""
    return _correr(con, f"""
        SELECT origen,
               100 * (coalesce(sum(fob_usd) FILTER (WHERE u12), 0) / sum(sum(fob_usd) FILTER (WHERE u12)) OVER ()
                    - coalesce(sum(fob_usd) FILTER (WHERE year(fecha) = $base), 0)
                      / sum(sum(fob_usd) FILTER (WHERE year(fecha) = $base)) OVER ()) AS puntos
        FROM importaciones
        {_donde(*f.condiciones(sin=("origen",)))}
        GROUP BY origen
        ORDER BY abs(puntos) DESC
        LIMIT 14""", {**f.parametros(), "base": base})


def peso_de_grupos(con, f: Filtros) -> Resultado:
    """Parte del FOB de cada año que le toca a cada grupo de origen."""
    return _correr(con, f"""
        SELECT year(fecha) AS anio, grupo,
               sum(fob_usd) / sum(sum(fob_usd)) OVER (PARTITION BY year(fecha)) AS peso
        FROM importaciones
        {_donde(*f.condiciones(sin=("origen",)))}
        GROUP BY anio, grupo
        ORDER BY anio, grupo""", f.parametros())


def series_de(con, f: Filtros, por: str, valores: list[str]) -> Resultado:
    """FOB por mes de cada origen (o rubro) de la lista, con todos los meses aunque no haya importaciones."""
    return _correr(con, f"""
        WITH meses AS (SELECT DISTINCT fecha FROM importaciones),
             elegidos AS (SELECT unnest($valores) AS {por}),
             serie AS (
                 SELECT fecha, {por}, sum(fob_usd) AS fob
                 FROM importaciones
                 {_donde(f"{por} IN (SELECT {por} FROM elegidos)", *f.condiciones(sin=(por,)))}
                 GROUP BY fecha, {por})
        SELECT fecha, {por}, coalesce(fob, 0) / 1e6 AS fob_m
        FROM meses CROSS JOIN elegidos LEFT JOIN serie USING (fecha, {por})
        ORDER BY {por}, fecha""", {**f.parametros(), "valores": list(valores)})


def arbol(con, f: Filtros) -> Resultado:
    """FOB y peso de cada capítulo dentro de su rubro, en los últimos 12 meses."""
    return _correr(con, f"""
        SELECT rubro, capitulo,
               sum(fob_usd) / 1e9 AS fob_mil_m,
               sum(fob_usd) / sum(sum(fob_usd)) OVER () AS peso
        FROM importaciones
        {_donde("u12", *f.condiciones(sin=("rubro",)))}
        GROUP BY rubro, capitulo
        HAVING sum(fob_usd) > 0
        ORDER BY fob_mil_m DESC""", f.parametros())


def rubro_por_grupo(con, f: Filtros | None = None) -> Resultado:
    """Peso de cada grupo de origen dentro de cada uno de los 10 rubros principales. Compara las dos dimensiones: no se filtra."""
    return _correr(con, """
        WITH por_rubro AS (
                 SELECT rubro, grupo, sum(fob_usd) AS fob
                 FROM importaciones
                 WHERE u12
                 GROUP BY rubro, grupo),
             con_total AS (
                 SELECT *, sum(fob) OVER (PARTITION BY rubro) AS fob_del_rubro
                 FROM por_rubro)
        SELECT rubro, grupo, fob / fob_del_rubro AS peso, fob_del_rubro / 1e9 AS fob_del_rubro_mil_m
        FROM con_total
        QUALIFY dense_rank() OVER (ORDER BY fob_del_rubro DESC) <= 10
        ORDER BY fob_del_rubro DESC, grupo""")


def variacion_de_capitulos(con, f: Filtros) -> Resultado:
    """Los 11 capítulos de más valor en los últimos 12 meses y cuánto cambiaron contra los 12 anteriores."""
    return _correr(con, f"""
        SELECT capitulo,
               sum(fob_usd) FILTER (WHERE u12) / 1e9 AS fob_mil_m,
               sum(fob_usd) FILTER (WHERE u12) / nullif(sum(fob_usd) FILTER (WHERE p12), 0) - 1 AS variacion
        FROM importaciones
        {_donde(*f.condiciones())}
        GROUP BY capitulo
        HAVING sum(fob_usd) FILTER (WHERE u12) > 0
        ORDER BY fob_mil_m DESC
        LIMIT 11""", f.parametros())


def vias_por_anio(con, f: Filtros) -> Resultado:
    """Peso de cada vía de transporte en el FOB de cada año."""
    return _correr(con, f"""
        SELECT year(fecha) AS anio, via,
               sum(fob_usd) / sum(sum(fob_usd)) OVER (PARTITION BY year(fecha)) AS peso
        FROM importaciones
        {_donde(*f.condiciones())}
        GROUP BY anio, via
        ORDER BY anio, via""", f.parametros())


def region_por_via(con, f: Filtros) -> Resultado:
    """Peso de cada vía en lo que llega de cada región, últimos 12 meses. Compara regiones: no se filtra por origen."""
    return _correr(con, f"""
        SELECT region, via,
               sum(fob_usd) / sum(sum(fob_usd)) OVER (PARTITION BY region) AS peso,
               sum(sum(fob_usd)) OVER (PARTITION BY region) / 1e9 AS fob_de_la_region_mil_m
        FROM importaciones
        {_donde("u12", "region <> 'Otros'", *f.condiciones(sin=("origen",)))}
        GROUP BY region, via
        HAVING sum(fob_usd) > 0
        ORDER BY fob_de_la_region_mil_m DESC, via""", f.parametros())


def valor_por_item(con, f: Filtros) -> Resultado:
    """FOB medio por ítem de despacho de cada vía, últimos 12 meses."""
    return _correr(con, f"""
        SELECT via, sum(fob_usd) / sum(items) AS fob_por_item, sum(items) AS items
        FROM importaciones
        {_donde("u12", *f.condiciones())}
        GROUP BY via
        HAVING sum(items) > 0
        ORDER BY fob_por_item DESC""", f.parametros())
