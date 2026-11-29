"""Cifras de referencia del resumen, calculadas con DuckDB: sirven para comprobar que cada tablero muestra lo mismo.

Tableau, Power BI y Streamlit leen el mismo resumen (tableau/importaciones_argentina.parquet) pero cada uno hace sus
cuentas a su manera: expresiones LOD en Tableau, medidas DAX en Power BI y consultas SQL en Streamlit. Este script las
hace una vez más, por separado, y las imprime para comparar a ojo o desde un test (streamlit_app/tests las usa).

Uso: python tableau/cifras_de_referencia.py
"""

import sys
from pathlib import Path

import duckdb

RESUMEN = Path(__file__).resolve().parent / "importaciones_argentina.parquet"


def cifras(con=None) -> dict:
    con = con or duckdb.connect()
    t = f"read_parquet('{RESUMEN.as_posix()}')"
    ultimo = con.sql(f"SELECT max(Fecha) FROM {t}").fetchone()[0]
    con.sql(f"""
        CREATE OR REPLACE TEMP VIEW base AS
        SELECT *, Fecha > DATE '{ultimo}' - INTERVAL 12 MONTH AS u12,
               Fecha > DATE '{ultimo}' - INTERVAL 24 MONTH AND Fecha <= DATE '{ultimo}' - INTERVAL 12 MONTH AS p12
        FROM {t}""")
    total, anterior = con.sql('SELECT sum("FOB USD") FILTER (u12), sum("FOB USD") FILTER (p12) FROM base').fetchone()

    def ranking(campo, n):
        return con.sql(f"""
            SELECT "{campo}", sum("FOB USD") FILTER (u12) / 1e9 AS fob, sum("FOB USD") FILTER (u12) / {total} AS peso
            FROM base GROUP BY 1 ORDER BY 2 DESC NULLS LAST LIMIT {n}""").fetchall()

    base_2019 = con.sql('SELECT sum("FOB USD") FROM base WHERE year(Fecha) = 2019').fetchone()[0]
    cambio = con.sql(f"""
        SELECT "País de origen",
               100 * (coalesce(sum("FOB USD") FILTER (u12), 0) / {total}
                      - coalesce(sum("FOB USD") FILTER (year(Fecha) = 2019), 0) / {base_2019}) AS puntos
        FROM base GROUP BY 1 ORDER BY abs(puntos) DESC LIMIT 6""").fetchall()
    variacion = con.sql("""
        SELECT "Capítulo", sum("FOB USD") FILTER (u12) / sum("FOB USD") FILTER (p12) - 1 AS variacion
        FROM base GROUP BY 1 HAVING sum("FOB USD") FILTER (u12) >= 1e9 ORDER BY 2 DESC""").fetchall()
    por_item = con.sql("""
        SELECT "Vía (grupo)", sum("FOB USD") FILTER (u12) / sum("Ítems") FILTER (u12) AS fob_por_item
        FROM base GROUP BY 1 ORDER BY 2 DESC""").fetchall()
    return {
        "último mes": ultimo, "FOB 12 meses (mil M)": total / 1e9, "FOB 12 meses anteriores (mil M)": anterior / 1e9,
        "variación": total / anterior - 1, "orígenes": ranking("País de origen", 8), "grupos": ranking("Grupo de origen", 6),
        "rubros": ranking("Rubro", 8), "vías": ranking("Vía (grupo)", 5), "cambio de peso desde 2019": cambio,
        "variación de los capítulos grandes": variacion, "FOB por ítem": por_item,
        "energía eléctrica excluida (mil M)": con.sql('SELECT sum("FOB energía eléctrica") / 1e9 FROM base').fetchone()[0],
    }


def main() -> int:
    if not RESUMEN.exists():
        print(f"No está {RESUMEN.name}: corré antes python tableau/preparar_datos.py", file=sys.stderr)
        return 1
    c = cifras()
    print(f"Último mes: {c['último mes']:%m/%Y}")
    print(f"FOB de los últimos 12 meses: USD {c['FOB 12 meses (mil M)']:.2f} mil millones "
          f"(anteriores: {c['FOB 12 meses anteriores (mil M)']:.2f}; variación: {c['variación']:+.1%})")
    for titulo in ("orígenes", "grupos", "rubros", "vías"):
        print(f"\n{titulo.capitalize()}:")
        for nombre, fob, peso in c[titulo]:
            print(f"  {nombre:<36} {fob:6.2f}  {peso:6.1%}")
    print("\nCambio de peso desde 2019, en puntos:")
    for nombre, puntos in c["cambio de peso desde 2019"]:
        print(f"  {nombre:<36} {puntos:+6.1f}")
    print("\nVariación de los capítulos de más de USD 1.000 millones:")
    for nombre, v in c["variación de los capítulos grandes"]:
        print(f"  {nombre:<36} {v:+7.1%}")
    print("\nFOB medio por ítem, en dólares:")
    for nombre, v in c["FOB por ítem"]:
        print(f"  {nombre:<36} {v:12,.0f}")
    print(f"\nEnergía eléctrica excluida: USD {c['energía eléctrica excluida (mil M)']:.1f} mil millones")
    return 0


if __name__ == "__main__":
    sys.exit(main())
