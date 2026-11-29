"""Pruebas del tablero de Streamlit: que corra en todas sus vistas y que sus cifras sean las del resumen.

Las cifras se calculan dos veces: con el SQL de consultas.py (DuckDB) y, acá, con pandas. Si el resumen de Tableau y
Power BI está en la máquina, se comparan además con tableau/cifras_de_referencia.py.

Uso: python -m pytest streamlit_app/tests -q
"""

import sys
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1]
RAIZ = APP.parent
sys.path.insert(0, str(APP))
sys.path.insert(0, str(RAIZ / "tableau"))
import consultas as q  # noqa: E402
import estilo  # noqa: E402
import graficos as g  # noqa: E402


def correr(**parametros) -> AppTest:
    at = AppTest.from_file(str(APP / "app.py"), default_timeout=60)
    for clave, valor in parametros.items():
        at.query_params[clave] = valor
    return at.run()


def texto(at: AppTest) -> str:
    return " ".join(m.value for m in at.markdown)


@pytest.fixture(scope="module")
def con():
    return q.conectar()


@pytest.fixture(scope="module")
def resumen() -> pd.DataFrame:
    """El mismo archivo, leído con pandas: la cuenta independiente."""
    df = pd.read_parquet(q.DATOS)
    df["fecha"] = pd.to_datetime(df["fecha"])
    ultimo = df["fecha"].max()
    df["u12"] = df["fecha"] > ultimo - pd.DateOffset(months=12)
    df["p12"] = (df["fecha"] > ultimo - pd.DateOffset(months=24)) & ~df["u12"]
    return df


# ── La app corre ───────────────────────────────────────────────────────────────
@pytest.mark.parametrize("idioma", ["es", "en"])
@pytest.mark.parametrize("pagina", range(5))
@pytest.mark.parametrize("filtros", [{}, {"o": "Brasil"}, {"r": "Maquinaria"}, {"o": "Italia", "r": "Combustibles"},
                                     {"tema": "claro", "o": "Tierra del Fuego y zonas francas"}])
def test_todas_las_vistas_corren(idioma, pagina, filtros):
    at = correr(lang=idioma, p=str(pagina), **filtros)
    assert not at.exception, [str(e.value) for e in at.exception]


def test_un_filtro_que_no_existe_se_ignora():
    at = correr(o="Atlántida", r="Unicornios", p="99")
    assert not at.exception
    assert [s.value for s in at.selectbox] == ["·", "·"]


# ── Las cifras ─────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("origen", [None, "Brasil", "China"])
def test_sql_y_pandas_dan_lo_mismo(con, resumen, origen):
    df = resumen if origen is None else resumen[resumen["origen"] == origen]
    tot = q.totales(con, q.Filtros(origen=origen)).datos.iloc[0]
    assert tot.fob_12m == pytest.approx(df.loc[df["u12"], "fob_usd"].sum(), rel=1e-9)
    assert tot.fob_12m_anteriores == pytest.approx(df.loc[df["p12"], "fob_usd"].sum(), rel=1e-9)

    por_rubro = q.ranking(con, q.Filtros(origen=origen), "rubro").datos.set_index("rubro")["peso"]
    esperado = df[df["u12"]].groupby("rubro")["fob_usd"].sum()
    esperado = (esperado / esperado.sum()).sort_values(ascending=False)
    assert por_rubro.index[0] == esperado.index[0]
    assert por_rubro.iloc[0] == pytest.approx(esperado.iloc[0], rel=1e-9)

    por_via = q.ranking(con, q.Filtros(origen=origen), "via").datos.set_index("via")["peso"]
    vias = df[df["u12"]].groupby("via")["fob_usd"].sum()
    assert por_via["Camión"] == pytest.approx(vias["Camión"] / vias.sum(), rel=1e-9)


def test_la_media_movil_es_el_promedio_de_12_meses(con, resumen):
    serie = q.mensual(con, q.Filtros()).datos
    mensual = resumen.groupby("fecha")["fob_usd"].sum().sort_index() / 1e9
    assert serie["media_movil_12m"].iloc[-1] == pytest.approx(mensual.iloc[-12:].mean(), rel=1e-9)
    assert len(serie) == resumen["fecha"].nunique()


def test_un_ranking_no_se_filtra_por_su_propia_dimension(con):
    """Con Brasil elegido, el ranking de orígenes sigue mostrando a todos: así puede resaltar a Brasil y su peso es sobre el total."""
    todos = q.ranking(con, q.Filtros(), "origen").datos
    con_brasil = q.ranking(con, q.Filtros(origen="Brasil"), "origen").datos
    pd.testing.assert_frame_equal(todos, con_brasil)
    assert "origen =" not in q.ranking(con, q.Filtros(origen="Brasil"), "origen").sql
    assert "origen = 'Brasil'" in q.ranking(con, q.Filtros(origen="Brasil"), "rubro").sql


@pytest.mark.parametrize("idioma", ["es", "en"])
@pytest.mark.parametrize("origen", [None, "Brasil"])
def test_las_tarjetas_muestran_esas_cifras(con, idioma, origen):
    g.configurar(estilo.TEMAS["oscuro"], idioma == "es")
    tot = q.totales(con, q.Filtros(origen=origen)).datos.iloc[0]
    rubro = q.ranking(con, q.Filtros(origen=origen), "rubro").datos.iloc[0]
    pagina = texto(correr(lang=idioma, **({"o": origen} if origen else {})))
    assert f"US$ {g.num(tot.fob_12m / 1e9, 1)}" in pagina
    assert g.flecha(tot.fob_12m / tot.fob_12m_anteriores - 1) in pagina
    assert g.pct(rubro["peso"]) in pagina


def test_coincide_con_las_cifras_de_referencia(con):
    """La misma cuenta que comprueba Tableau y Power BI, si el resumen completo está en la máquina."""
    if not (RAIZ / "tableau" / "importaciones_argentina.parquet").exists():
        pytest.skip("falta tableau/importaciones_argentina.parquet (lo deja tableau/preparar_datos.py)")
    from cifras_de_referencia import cifras
    c = cifras()
    tot = q.totales(con, q.Filtros()).datos.iloc[0]
    assert tot.fob_12m / 1e9 == pytest.approx(c["FOB 12 meses (mil M)"], rel=1e-9)
    assert tot.fob_12m / tot.fob_12m_anteriores - 1 == pytest.approx(c["variación"], rel=1e-9)
    for por, clave in (("origen", "orígenes"), ("rubro", "rubros"), ("via", "vías")):
        nuestro = q.ranking(con, q.Filtros(), por).datos
        for (nombre, fob, peso), fila in zip(c[clave], nuestro.itertuples()):
            assert getattr(fila, por) == nombre
            assert fila.fob_mil_m == pytest.approx(fob, rel=1e-9)
            assert fila.peso == pytest.approx(peso, rel=1e-9)
    cambio = q.cambio_de_peso(con, q.Filtros(), 2019).datos
    for (nombre, puntos), fila in zip(c["cambio de peso desde 2019"], cambio.itertuples()):
        assert fila.origen == nombre and fila.puntos == pytest.approx(puntos, rel=1e-9)
    por_item = q.valor_por_item(con, q.Filtros()).datos.set_index("via")["fob_por_item"]
    for nombre, valor in c["FOB por ítem"]:
        assert por_item[nombre] == pytest.approx(valor, rel=1e-9)


# ── Lo que se publica ──────────────────────────────────────────────────────────
def test_los_datos_publicados_son_solo_agregados(resumen):
    """En el repo va un resumen por mes, capítulo, origen y vía: sin despachos, empresas ni posiciones completas."""
    esperadas = {"fecha", "n_capitulo", "capitulo", "rubro", "origen", "origen_en", "iso3", "region", "grupo", "via", "fob_usd",
                 "items", "fob_electrica"}
    assert set(resumen.columns) - {"u12", "p12"} == esperadas
    assert not resumen.duplicated(["fecha", "capitulo", "origen", "via"]).any()
    assert resumen["n_capitulo"].str.len().max() == 2


def test_los_colores_son_los_de_tableau_y_power_bi():
    """Un color sigue a su categoría en las tres herramientas: la paleta oscura es la de tableau/diseno.py."""
    import diseno as d
    oscuro = estilo.TEMAS["oscuro"]
    assert {grupo: oscuro[clave] for grupo, clave in estilo.COLOR_GRUPO.items()} == d.COLOR_GRUPO
    assert {via: oscuro[clave] for via, clave in estilo.COLOR_VIA.items()} == d.COLOR_VIA
    assert (oscuro["papel"], oscuro["tinta"], oscuro["magenta"]) == (d.PAGINA, d.TINTA, d.MAGENTA)


def test_todos_los_origenes_tienen_nombre_en_ingles(con):
    """Ningún origen sale en la versión en inglés con el nombre crudo de la base."""
    from textos import ORIGENES_EN
    meta = q.metadatos(con)
    sin_nombre = [o for o in meta["origenes"] if not meta["origen_en"].get(o) and o not in ORIGENES_EN]
    assert sin_nombre == []
