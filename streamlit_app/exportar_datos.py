"""Deja en streamlit_app/datos/ lo que lee el tablero de Streamlit, y nada más.

Parte del mismo resumen que usan Tableau y Power BI (tableau/importaciones_argentina.parquet, que arma
tableau/preparar_datos.py con DuckDB) y lo deja con las columnas que la app consulta: una fila por mes, capítulo,
país de origen y vía de transporte, con el valor FOB y la cantidad de ítems. Son agregados de datos abiertos de ARCA:
no hay despachos, empresas ni posiciones arancelarias completas.

Uso: python streamlit_app/exportar_datos.py
"""

import json
import sys
from pathlib import Path

import duckdb

AQUI = Path(__file__).resolve().parent
TABLEAU = AQUI.parent / "tableau"
RESUMEN = TABLEAU / "importaciones_argentina.parquet"
SALIDA = AQUI / "datos" / "importaciones.parquet"
PROCESO = AQUI / "datos" / "proceso.json"

sys.path.insert(0, str(TABLEAU))
from referencias import PAIS  # noqa: E402


def main() -> int:
    if not RESUMEN.exists():
        print(f"No está {RESUMEN.name}: corré antes python tableau/preparar_datos.py", file=sys.stderr)
        return 1
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    # El código ISO de cada país, para que el mapa lo ubique sin adivinar por el nombre
    con.execute("CREATE TABLE iso (origen VARCHAR, iso3 VARCHAR)")
    con.executemany("INSERT INTO iso VALUES (?, ?)", [(nombre, iso3) for nombre, iso3, _ in PAIS.values() if iso3])
    con.execute(f"""
        COPY (
            SELECT
                r.Fecha                          AS fecha,
                r."N.º de capítulo"              AS n_capitulo,
                r."Capítulo"                     AS capitulo,
                r.Rubro                          AS rubro,
                r."País de origen"               AS origen,
                r."País (mapa)"                  AS origen_en,
                iso.iso3                         AS iso3,
                r."Región"                       AS region,
                r."Grupo de origen"              AS grupo,
                r."Vía (grupo)"                  AS via,
                sum(r."FOB USD")                 AS fob_usd,
                sum(r."Ítems")::INTEGER          AS items,
                sum(r."FOB energía eléctrica")   AS fob_electrica
            FROM read_parquet('{RESUMEN.as_posix()}') AS r
            LEFT JOIN iso ON iso.origen = r."País de origen"
            GROUP BY ALL
            ORDER BY fecha, origen, n_capitulo, via
        ) TO '{SALIDA.as_posix()}' (FORMAT PARQUET, COMPRESSION ZSTD, COMPRESSION_LEVEL 19)""")
    filas, desde, hasta = con.execute(
        f"SELECT count(*), min(fecha), max(fecha) FROM read_parquet('{SALIDA.as_posix()}')").fetchone()

    # Cifras del proceso que la página de método cuenta: salen del resumen, no se escriben a mano
    origen = json.loads((TABLEAU / "datos_del_tablero.json").read_text(encoding="utf-8"))
    PROCESO.write_text(json.dumps({
        "filas_de_la_fuente": origen["filas_de_la_fuente"],
        "items_de_despacho": origen["items_de_despacho"],
        "filas_del_resumen": filas,
        "energia_electrica_items": origen["energia_electrica_excluida"]["items"],
        "energia_electrica_fob_musd": origen["energia_electrica_excluida"]["fob_declarado_musd"],
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{SALIDA.name}: {filas:,} filas, de {desde:%m/%Y} a {hasta:%m/%Y}, {SALIDA.stat().st_size / 1e6:.2f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
