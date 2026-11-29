"""Importaciones de Argentina: el tablero en Streamlit, con la marca de GlobalAIze, en castellano y en inglés.

Es el mismo análisis que el tablero de Tableau (tableau/) y el informe de Power BI (powerbi/): mismas cinco páginas,
mismos paneles y mismas cifras, sobre el mismo resumen que arma DuckDB. Lo que cambia es la herramienta: acá cada panel
es una consulta SQL (consultas.py) dibujada con Plotly (graficos.py), y los dos filtros de arriba valen para todo.

Lee streamlit_app/datos/importaciones.parquet, que deja exportar_datos.py. No necesita credenciales.

Uso:
    pip install -r streamlit_app/requirements.txt
    streamlit run streamlit_app/app.py
"""

import base64
import html
import json
import re
from contextlib import contextmanager
from functools import partial
from pathlib import Path

import pandas as pd
import streamlit as st

import consultas as q
import estilo
import graficos as g
from textos import CAPITULOS_EN, GRUPOS_EN, ORIGENES_EN, REGIONES_EN, RUBROS_EN, TEXTOS, VIAS_EN

AQUI = Path(__file__).resolve().parent
REPO = "https://github.com/mauroemartinez/analisis_datos_comex_arca"
HITOS = ["2020-03-01", "2022-10-01", "2023-12-01", "2025-04-01"]     # cambios de reglas que se marcan en la evolución mensual
GRUPOS = ["Brasil", "China", "Unión Europea", "Estados Unidos", "Áreas especiales", "Resto del mundo"]
TODO = "·"                                                          # la opción "todos" de los filtros (None deja el control vacío)

st.set_page_config(page_title="Importaciones de Argentina | GlobalAIze", page_icon=str(AQUI / "assets" / "globalaize-favicon.svg"),
                   layout="wide", initial_sidebar_state="collapsed")

# ── Idioma y tema: llegan por la URL (?lang=en, ?tema=claro) y se cambian con los botones del encabezado ──────
IDIOMA = "en" if st.query_params.get("lang") == "en" else "es"
T = TEXTOS[IDIOMA]
if st.query_params.get("tema") in ("claro", "oscuro"):
    OSCURO = st.query_params["tema"] == "oscuro"
else:
    try:
        OSCURO = (st.context.theme.type or "dark") != "light"
    except Exception:
        OSCURO = True
C = estilo.TEMAS["oscuro" if OSCURO else "claro"]
estilo.aplicar(C)
g.configurar(C, IDIOMA == "es")


# ── Datos: una conexión de DuckDB para toda la app y el resultado de cada consulta en caché ──────────────────
@st.cache_resource(show_spinner=False)
def base():
    return q.conectar()


@st.cache_data(show_spinner=False)
def metadatos() -> dict:
    return q.metadatos(base().cursor())


@st.cache_data(show_spinner=False)
def pedir(consulta: str, origen: str | None, rubro: str | None, **extra) -> q.Resultado:
    """Corre una consulta de consultas.py con lo elegido en la página. Cada sesión usa su propio cursor."""
    return getattr(q, consulta)(base().cursor(), q.Filtros(origen, rubro), **extra)


META = metadatos()
ULTIMO, PRIMERO = pd.Timestamp(META["ultimo"]), pd.Timestamp(META["primero"])
BASE = int(PRIMERO.year)
PROCESO = json.loads((AQUI / "datos" / "proceso.json").read_text(encoding="utf-8"))


# ── Nombres y formatos ─────────────────────────────────────────────────────────
def nombre(valor: str, tipo: str) -> str:
    """El nombre de una categoría en el idioma de la página (los datos vienen en castellano)."""
    if IDIOMA == "es" or valor is None:
        return valor
    if tipo == "origen":
        return META["origen_en"].get(valor) or ORIGENES_EN.get(valor, valor)
    if tipo == "capitulo":
        return CAPITULOS_EN.get(META["capitulos"].get(valor, ""), valor)
    return {"rubro": RUBROS_EN, "grupo": GRUPOS_EN, "region": REGIONES_EN, "via": VIAS_EN}[tipo].get(valor, valor)


def mes_anio(f: pd.Timestamp) -> str:
    return f"{T['meses'][f.month - 1]} {f.year}"


def mes_largo(f: pd.Timestamp) -> str:
    if IDIOMA == "en":
        return f.strftime("%B %Y")
    largos = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
    return f"{largos[f.month - 1]} de {f.year}"


VENTANA = f"{mes_anio(ULTIMO - pd.DateOffset(months=11))} {T['a']} {mes_anio(ULTIMO)}"
VENTANA_ANTERIOR = f"{mes_anio(ULTIMO - pd.DateOffset(months=23))} {T['a']} {mes_anio(ULTIMO - pd.DateOffset(months=12))}"


def dinero(mil_m: float, dec: int = 1) -> str:
    return f"{T['usd']} {g.num(mil_m, dec)} {T['mil_m']}"


def alcance(texto: str, f: q.Filtros, sin: tuple[str, ...] = ()) -> str:
    """El contexto del panel, con lo que tiene filtrado: cada panel dice sobre qué recorte está calculado."""
    activos = [nombre(getattr(f, campo), campo) for campo in ("origen", "rubro") if getattr(f, campo) and campo not in sin]
    return texto + "".join(f" · <b>{html.escape(a)}</b>" for a in activos)


# ── Piezas de la página ────────────────────────────────────────────────────────
PALABRAS_SQL = ("WITH", "SELECT", "DISTINCT", "FROM", "WHERE", "GROUP BY", "HAVING", "ORDER BY", "LIMIT", "QUALIFY", "LEFT JOIN", "CROSS JOIN",
                "USING", "PARTITION BY", "ROWS BETWEEN", "PRECEDING", "CURRENT ROW", "FILTER", "OVER", "AND", "AS", "IN", "DESC")
PATRON_SQL = re.compile(r"\b(" + "|".join(p.replace(" ", r"\s") for p in PALABRAS_SQL) + r")\b")


def tabla_html(df: pd.DataFrame, limite: int = 200) -> str:
    """Los datos de un panel como tabla: la vista sin gráfico de cada panel. Los textos van escapados."""
    def celda(v) -> tuple[str, bool]:
        if isinstance(v, pd.Timestamp):
            return v.strftime("%Y-%m"), False
        if isinstance(v, float):
            return ("" if pd.isna(v) else g.num(v, 0 if abs(v) >= 1000 else 3)), True
        if isinstance(v, int):
            return str(v), True
        return html.escape("" if v is None else str(v)), False
    filas = []
    for fila in df.head(limite).itertuples(index=False):
        celdas = [celda(v.item() if hasattr(v, "item") else v) for v in fila]
        filas.append("<tr>" + "".join(f'<td class="{"n" if n else ""}">{t}</td>' for t, n in celdas) + "</tr>")
    numericas = [pd.api.types.is_numeric_dtype(df[c]) for c in df.columns]
    cabeza = "".join(f'<th class="{"n" if n else ""}">{html.escape(str(c))}</th>' for c, n in zip(df.columns, numericas))
    return f'<div class="tabla"><table><thead><tr>{cabeza}</tr></thead><tbody>{"".join(filas)}</tbody></table></div>'


def sql_y_datos(clave: str, resultado: q.Resultado) -> None:
    """El botón de cada panel: la consulta SQL que lo arma, sus filas y la descarga."""
    with st.container(key=f"sql_{clave}"):
        with st.popover(T["sql_y_datos"]):
            sql = PATRON_SQL.sub(r"<b>\1</b>", html.escape(resultado.sql))
            # Un <div> con los saltos de línea respetados por CSS: Streamlit reemplaza los <pre> por su propio bloque de código
            st.markdown(f'<div class="sql-nota">{T["sql_nota"]}</div><div class="sql">{sql}</div>{tabla_html(resultado.datos)}',
                        unsafe_allow_html=True)
            st.download_button(T["descargar"], resultado.datos.to_csv(index=False).encode("utf-8"), file_name=f"{clave}.csv",
                               mime="text/csv", key=f"csv_{clave}")


@contextmanager
def panel(clave: str, titulo: str, contexto: str = "", resultado: q.Resultado | None = None, leyenda: list | None = None):
    """Un panel de vidrio: título, contexto, leyenda, el contenido y el botón de SQL y datos."""
    with st.container(key=f"panel_{clave}"):
        chips = "".join(f'<span><i class="{"linea" if forma == "linea" else ""}" style="background:{color}"></i>{html.escape(texto)}</span>'
                        for forma, color, texto in (leyenda or []))
        st.markdown(f'<div class="p-titulo">{titulo}</div>' + (f'<div class="p-contexto">{contexto}</div>' if contexto else "")
                    + (f'<div class="leyenda">{chips}</div>' if chips else ""), unsafe_allow_html=True)
        yield
        if resultado is not None:
            sql_y_datos(clave, resultado)


def al_elegir(clave_del_grafico: str, campo: str) -> None:
    """Un clic en una barra o en un país elige ese valor en el filtro de arriba; un segundo clic lo suelta."""
    estado = st.session_state.get(clave_del_grafico) or {}
    puntos = (estado.get("selection") or {}).get("points") or []
    if not puntos:
        return
    datos = puntos[0].get("customdata")
    elegido = datos[0] if isinstance(datos, (list, tuple)) and datos else datos
    if elegido in META["origenes" if campo == "origen" else "rubros"]:
        st.session_state[campo] = TODO if st.session_state.get(campo) == elegido else elegido


def dibujar(fig, clave: str, campo: str | None = None) -> None:
    """Muestra un gráfico. Si se le pasa un campo, sus marcas se pueden elegir con un clic."""
    config = {"displayModeBar": False, "scrollZoom": False, "doubleClick": False}
    if campo is None:
        st.plotly_chart(fig, width="stretch", config=config, key=f"g_{clave}", theme=None)
        return
    # La clave cambia con lo elegido: así el gráfico vuelve a nacer sin una selección vieja
    k = f"g_{clave}_{st.session_state.get(campo) or TODO}"
    st.plotly_chart(fig, width="stretch", config=config, key=k, theme=None, on_select=partial(al_elegir, k, campo),
                    selection_mode="points")


def sin_datos() -> None:
    st.markdown(f'<div class="aviso">{T["sin_datos"]}</div>', unsafe_allow_html=True)


def con_lo_elegido(df: pd.DataFrame, campo: str, elegido: str | None, cantidad: int) -> pd.DataFrame:
    """Los primeros de un ranking y, si lo elegido quedó afuera, también su fila."""
    arriba = df.head(cantidad)
    if elegido and elegido not in set(arriba[campo]):
        arriba = pd.concat([arriba.head(cantidad - 1), df[df[campo] == elegido]])
    return arriba


def tarjetas(f: q.Filtros, origenes: pd.DataFrame, rubros: pd.DataFrame) -> None:
    """Las cuatro cifras de la página, siempre sobre lo elegido."""
    tot = pedir("totales", f.origen, f.rubro).datos.iloc[0]
    fob = 0.0 if pd.isna(tot.fob_12m) else tot.fob_12m
    anterior = None if pd.isna(tot.fob_12m_anteriores) or tot.fob_12m_anteriores == 0 else tot.fob_12m_anteriores

    def principal(df: pd.DataFrame, campo: str, otro: str) -> tuple[str, str, str]:
        elegido = getattr(f, campo)
        fila = df[df[campo] == elegido] if elegido else df.head(1)
        rotulo = T[f"k_{campo}_elegido" if elegido else f"k_{campo}"]
        nota = alcance(T["k_nota_peso"], f, sin=(campo,))
        if fila.empty:
            return rotulo, "–", nota
        fila = fila.iloc[0]
        valor = f'<span class="nombre">{html.escape(nombre(fila[campo], campo))}</span><span class="peso">{g.pct(fila["peso"])}</span>'
        return rotulo, valor, nota

    cifras = [
        (T["k_importado"], dinero(fob / 1e9), VENTANA, ""),
        (T["k_variacion"], g.flecha(fob / anterior - 1) if anterior else "–", VENTANA_ANTERIOR if anterior else T["k_sin_anterior"], ""),
        (*principal(origenes, "origen", "rubro"), "texto"),
        (*principal(rubros, "rubro", "origen"), "texto"),
    ]
    st.markdown('<div class="tarjetas">' + "".join(
        f'<div class="tarjeta vidrio"><div class="rotulo">{rotulo}</div><div class="valor {clase}">{valor}</div>'
        f'<div class="nota">{nota}</div></div>' for rotulo, valor, nota, clase in cifras) + "</div>", unsafe_allow_html=True)


def ranking_de_barras(clave: str, df: pd.DataFrame, campo: str, colores: list[str], alto: int, elegible: bool = True) -> None:
    f = FILTROS
    elegido = getattr(f, campo, None)
    if df.empty:
        sin_datos()
        return
    fig = g.barras(
        nombres=[nombre(v, campo) for v in df[campo]], valores=list(df["fob_mil_m"]),
        etiquetas=[f"{g.num(v, 1)}  ·  {g.pct(p)}" for v, p in zip(df["fob_mil_m"], df["peso"])],
        colores=colores, claves=list(df[campo]),
        detalle=[f"{dinero(v, 2)} · {g.pct(p)}" for v, p in zip(df["fob_mil_m"], df["peso"])],
        alto=alto, resaltado=elegido)
    dibujar(fig, clave, campo if elegible and campo in ("origen", "rubro") else None)


# ── Páginas ────────────────────────────────────────────────────────────────────
def pagina_panorama(f: q.Filtros) -> None:
    por_origen = pedir("ranking", f.origen, f.rubro, por="origen")
    por_rubro = pedir("ranking", f.origen, f.rubro, por="rubro")
    por_via = pedir("ranking", f.origen, f.rubro, por="via")
    serie = pedir("mensual", f.origen, f.rubro)
    tarjetas(f, por_origen.datos, por_rubro.datos)
    izquierda, derecha = st.columns([1.95, 1], gap="small")
    with izquierda:
        with panel("evolucion", T["t_evolucion"], alcance(T["c_evolucion"], f), serie,
                   leyenda=[("area", C["cian"], T["s_mes"]), ("linea", C["tinta"], T["s_media"])]):
            dibujar(g.evolucion(serie.datos, list(zip(HITOS, T["hitos"])), T["s_mes"], T["s_media"], 250), "evolucion")
        a, b = st.columns(2, gap="small")
        with a, panel("rubros", T["t_rubros"], alcance(T["c_rubros"], f, sin=("rubro",)), por_rubro):
            df = con_lo_elegido(por_rubro.datos, "rubro", f.rubro, 7)
            ranking_de_barras("rubros", df, "rubro", [C["cian"]] * len(df), 232)
        with b, panel("vias", T["t_vias"], alcance(T["c_vias"], f), por_via):
            df = por_via.datos.set_index("via").reindex(q.VIAS).dropna(subset=["fob_mil_m"]).reset_index()
            ranking_de_barras("vias", df, "via", [C[estilo.COLOR_VIA[v]] for v in df["via"]], 232, elegible=False)
    with derecha:
        with panel("origenes", T["t_origenes"], alcance(T["c_origenes"], f, sin=("origen",)), por_origen,
                   leyenda=[("area", C[estilo.COLOR_GRUPO[grupo]], nombre(grupo, "grupo")) for grupo in GRUPOS]):
            df = con_lo_elegido(por_origen.datos, "origen", f.origen, 12)
            ranking_de_barras("origenes", df, "origen", [C[estilo.COLOR_GRUPO[grupo]] for grupo in df["grupo"]], 540)


def pagina_origenes(f: q.Filtros) -> None:
    por_origen = pedir("ranking", f.origen, f.rubro, por="origen")
    cambio = pedir("cambio_de_peso", f.origen, f.rubro, base=BASE)
    grupos = pedir("peso_de_grupos", f.origen, f.rubro)
    a, b = st.columns([1.55, 1], gap="small")
    with a, panel("mapa", T["t_mapa"], alcance(T["c_mapa"].format(ventana=VENTANA), f, sin=("origen",)), por_origen):
        paises = por_origen.datos.dropna(subset=["iso3"])
        if paises.empty:
            sin_datos()
        else:
            dibujar(g.mapa(paises, [nombre(o, "origen") for o in paises["origen"]],
                           [f"{dinero(v, 2)} · {g.pct(p)}" for v, p in zip(paises["fob_mil_m"], paises["peso"])], 372, f.origen),
                    "mapa", "origen")
    with b, panel("cambio", T["t_cambio"], alcance(T["c_cambio"].format(base=BASE), f, sin=("origen",)), cambio):
        df = cambio.datos.dropna(subset=["puntos"]).sort_values("puntos", ascending=False)
        if df.empty:
            sin_datos()
        else:
            dibujar(g.barras_divergentes([nombre(o, "origen") for o in df["origen"]], list(df["puntos"]),
                                         [g.con_signo(v) for v in df["puntos"]], list(df["origen"]),
                                         [f"{g.con_signo(v, 2)} {T['puntos']}" for v in df["puntos"]], 372, f.origen), "cambio", "origen")
    c, d = st.columns([1, 1.3], gap="small")
    socios = {s: nombre(s, "grupo") for s in q.SOCIOS}
    with c, panel("grupos", T["t_grupos"], alcance(T["c_grupos"], f, sin=("origen",)), grupos,
                  leyenda=[("linea", C[estilo.COLOR_GRUPO[s]], socios[s]) for s in q.SOCIOS]):
        tabla = grupos.datos[grupos.datos["grupo"].isin(q.SOCIOS)].pivot(index="anio", columns="grupo", values="peso")
        tabla = tabla.reindex(columns=[s for s in q.SOCIOS if s in tabla.columns]).fillna(0)
        if tabla.empty:
            sin_datos()
        else:
            dibujar(g.lineas(tabla.rename(columns=socios), {socios[s]: C[estilo.COLOR_GRUPO[s]] for s in q.SOCIOS}, 234), "grupos")
    with d:
        multiples_de("origen", por_origen.datos, f, T["t_multiples_origen"])


def multiples_de(campo: str, ranking: pd.DataFrame, f: q.Filtros, titulo: str) -> None:
    """Seis gráficos chicos con la evolución mensual de los principales (y de lo elegido, si no está entre ellos)."""
    principales = list(con_lo_elegido(ranking, campo, getattr(f, campo), 6)[campo])
    series = pedir("series_de", f.origen, f.rubro, por=campo, valores=principales)
    with panel(f"multiples_{campo}", titulo, alcance(T["c_multiples"], f, sin=(campo,)), series):
        if series.datos.empty:
            sin_datos()
        else:
            dibujar(g.multiples(series.datos, campo, [(v, nombre(v, campo)) for v in principales], 256, getattr(f, campo)),
                    f"multiples_{campo}")


def pagina_productos(f: q.Filtros) -> None:
    arbol = pedir("arbol", f.origen, f.rubro)
    matriz = pedir("rubro_por_grupo", None, None)
    subas = pedir("variacion_de_capitulos", f.origen, f.rubro)
    por_rubro = pedir("ranking", f.origen, f.rubro, por="rubro")
    a, b = st.columns(2, gap="small")
    with a, panel("arbol", T["t_arbol"], alcance(T["c_arbol"].format(ventana=VENTANA), f, sin=("rubro",)), arbol):
        if arbol.datos.empty:
            sin_datos()
        else:
            dibujar(g.arbol(arbol.datos, lambda r: nombre(r, "rubro"), lambda c: nombre(c, "capitulo"), 372, f.rubro), "arbol")
    with b, panel("matriz", T["t_matriz"], T["c_matriz"], matriz):
        df = matriz.datos
        orden = list(df.drop_duplicates("rubro")["rubro"])
        valores = df.pivot(index="rubro", columns="grupo", values="peso").reindex(index=orden, columns=GRUPOS).fillna(0)
        valores.index = [nombre(r, "rubro") for r in valores.index]
        valores.columns = [nombre(c, "grupo").replace(" ", "<br>", 1) if len(nombre(c, "grupo")) > 9 else nombre(c, "grupo") for c in valores.columns]
        textos = valores.map(lambda v: g.pct(v, 0))
        dibujar(g.calor(valores, textos, valores.map(lambda v: g.pct(v, 1)), 372), "matriz")
    c, d = st.columns([1, 1.3], gap="small")
    with c, panel("subas", T["t_subas"], alcance(T["c_subas"].format(ventana=VENTANA), f), subas):
        df = subas.datos.dropna(subset=["variacion"]).sort_values("variacion", ascending=False)
        if df.empty:
            sin_datos()
        else:
            dibujar(g.barras_divergentes([nombre(v, "capitulo") for v in df["capitulo"]], list(df["variacion"]),
                                         [g.flecha(v) for v in df["variacion"]], list(df["capitulo"]),
                                         [f"{g.flecha(v)} · {dinero(m, 2)}" for v, m in zip(df["variacion"], df["fob_mil_m"])], 256), "subas")
    with d:
        multiples_de("rubro", por_rubro.datos, f, T["t_multiples_rubro"])


def pagina_logistica(f: q.Filtros) -> None:
    por_anio = pedir("vias_por_anio", f.origen, f.rubro)
    por_region = pedir("region_por_via", f.origen, f.rubro)
    serie = pedir("mensual", f.origen, f.rubro)
    por_item = pedir("valor_por_item", f.origen, f.rubro)
    vias = {v: nombre(v, "via") for v in q.VIAS}
    a, b = st.columns(2, gap="small")
    with a, panel("vias_por_anio", T["t_vias_anio"], alcance(T["c_vias_anio"], f), por_anio,
                  leyenda=[("area", C[estilo.COLOR_VIA[v]], vias[v]) for v in q.VIAS]):
        tabla = por_anio.datos.pivot(index="anio", columns="via", values="peso")
        tabla = tabla.reindex(columns=[v for v in q.VIAS if v in tabla.columns])
        if tabla.empty:
            sin_datos()
        else:
            dibujar(g.apiladas(tabla.rename(columns=vias), {vias[v]: C[estilo.COLOR_VIA[v]] for v in q.VIAS}, 290), "vias_por_anio")
    with b, panel("region_por_via", T["t_region_via"], alcance(T["c_region_via"], f, sin=("origen",)), por_region):
        df = por_region.datos
        if df.empty:
            sin_datos()
        else:
            orden = list(df.drop_duplicates("region")["region"])
            valores = df.pivot(index="region", columns="via", values="peso").reindex(index=orden, columns=q.VIAS).fillna(0)
            valores.index = [nombre(r, "region") for r in valores.index]
            valores.columns = [vias[v].replace(" ", "<br>", 1) if len(vias[v]) > 9 else vias[v] for v in valores.columns]
            dibujar(g.calor(valores, valores.map(lambda v: g.pct(v, 0)), valores.map(lambda v: g.pct(v, 1)), 312), "region_por_via")
    c, d = st.columns([1.9, 1], gap="small")
    with c, panel("calendario", T["t_calendario"], alcance(T["c_calendario"], f), serie):
        df = serie.datos.assign(anio=serie.datos["fecha"].dt.year, mes=serie.datos["fecha"].dt.month)
        valores = df.pivot(index="anio", columns="mes", values="fob_mil_m").reindex(columns=range(1, 13))
        valores.index = [str(a) for a in valores.index]
        valores.columns = T["meses"]
        dibujar(g.calor(valores, valores.map(lambda v: "" if pd.isna(v) else g.num(v, 1)),
                        valores.map(lambda v: "" if pd.isna(v) else dinero(v, 2)), 276), "calendario")
    ductos = por_item.datos[por_item.datos["via"] == "Ductos"]
    nota = T["c_item_ductos"].format(valor=f"{T['usd']} {g.num(ductos['fob_por_item'].iloc[0] / 1e6, 1)} M") if not ductos.empty else ""
    with d, panel("valor_por_item", T["t_item"], alcance(f"{T['c_item']}. {nota}".rstrip(". ") + ".", f), por_item):
        df = por_item.datos[por_item.datos["via"] != "Ductos"]
        if df.empty:
            sin_datos()
        else:
            fig = g.barras([vias[v] for v in df["via"]], list(df["fob_por_item"]), [f"{T['usd']} {g.num(v, 0)}" for v in df["fob_por_item"]],
                           [C[estilo.COLOR_VIA[v]] for v in df["via"]], list(df["via"]),
                           [f"{T['usd']} {g.num(v, 0)} · {g.num(n, 0)} {T['items']}" for v, n in zip(df["fob_por_item"], df["items"])], 262)
            dibujar(fig, "valor_por_item")


def pagina_metodo(f: q.Filtros) -> None:
    electrica, items = pedir("energia", None, None), pedir("cobertura", None, None)
    cifras = dict(
        fuente=g.num(PROCESO["filas_de_la_fuente"] / 1e6, 0), items=g.num(PROCESO["items_de_despacho"] / 1e6, 0),
        filas=g.num(PROCESO["filas_del_resumen"], 0), desde=mes_largo(PRIMERO), hasta=mes_largo(ULTIMO),
        e_items=g.num(PROCESO["energia_electrica_items"], 0), e_fob=g.num(PROCESO["energia_electrica_fob_musd"] / 1e3, 0), repo=REPO)
    a, b = st.columns(2, gap="small")
    with a:
        with panel("metodo", T["t_metodo"]):
            st.markdown('<div class="metodo">' + "".join(
                f'<div class="bloque"><b>{rotulo}</b><span>{texto.format(**cifras)}</span></div>' for rotulo, texto in T["metodo"]) + "</div>",
                unsafe_allow_html=True)
        with panel("modelo", T["t_modelo"]):
            peso = (AQUI / "datos" / "importaciones.parquet").stat().st_size / 1e6
            texto = T["modelo"].format(filas=g.num(META["filas"], 0), mb=g.num(peso, 1))
            texto = re.sub(r"`([^`]+)`", r"<code>\1</code>", re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", texto))
            st.markdown(f'<div class="metodo"><div class="bloque"><span>{texto}</span></div></div>', unsafe_allow_html=True)
    with b:
        with panel("energia", T["t_energia"], T["c_energia"], electrica,
                   leyenda=[("area", C["cian"], T["s_combustibles"]), ("linea", C["magenta"], T["s_electrica"])]):
            dibujar(g.columnas_y_linea(electrica.datos, "anio", "combustibles_mil_m", "energia_electrica_mil_m",
                                       (T["s_combustibles"], T["s_electrica"]), 300), "energia")
        with panel("cobertura", T["t_cobertura"], T["c_cobertura"], items):
            dibujar(g.area(items.datos, "fecha", "items_miles", C["verde_azulado"], 250), "cobertura")


PAGINAS = [pagina_panorama, pagina_origenes, pagina_productos, pagina_logistica, pagina_metodo]


# ── Estado inicial: lo que trae la URL (página, origen y rubro), para que un link lleve a una vista armada ─────
def _indice(valor: str | None, cantidad: int) -> int:
    try:
        return int(valor) if 0 <= int(valor) < cantidad else 0
    except (TypeError, ValueError):
        return 0


if "pagina" not in st.session_state:
    st.session_state["pagina"] = T["paginas"][_indice(st.query_params.get("p"), len(PAGINAS))]
    st.session_state["origen"] = st.query_params.get("o") if st.query_params.get("o") in META["origenes"] else TODO
    st.session_state["rubro"] = st.query_params.get("r") if st.query_params.get("r") in META["rubros"] else TODO
# Streamlit descarta el estado de un control que no se dibujó en la corrida anterior: se lo reafirma
for _clave in ("origen", "rubro"):
    st.session_state[_clave] = st.session_state.get(_clave) or TODO
# Si se suelta la página activa, el control queda sin nada elegido: vuelve a la que estaba
if st.session_state.get("pagina") not in T["paginas"]:
    st.session_state["pagina"] = T["paginas"][st.session_state.get("pagina_idx", 0)]
PAGINA = st.session_state["pagina_idx"] = T["paginas"].index(st.session_state["pagina"])


# ── Encabezado ─────────────────────────────────────────────────────────────────
def _conmutador(opciones: list[tuple[str, str, bool, str]]) -> str:
    return '<div class="idiomas">' + "".join(
        f'<a href="{href}" target="_self" class="{"activo" if activo else ""}" aria-label="{etiqueta}">{contenido}</a>'
        for href, contenido, activo, etiqueta in opciones) + "</div>"


def _link(**cambios) -> str:
    """La URL de esta misma vista con el tema o el idioma cambiados."""
    from urllib.parse import urlencode
    actual = {"lang": IDIOMA, "tema": "oscuro" if OSCURO else "claro", "p": PAGINA,
              "o": st.session_state.get("origen"), "r": st.session_state.get("rubro")}
    actual.update(cambios)
    return "?" + urlencode({k: v for k, v in actual.items() if v not in (None, "", TODO)})


logo = base64.b64encode((AQUI / "assets" / C["logo"].format(idioma=IDIOMA)).read_bytes()).decode()
st.markdown(
    f'<div class="cabecera"><div class="encabezado"><img src="data:image/svg+xml;base64,{logo}" alt="GlobalAIze">'
    f'<div><div class="titulo">{T["titulo"]}</div><div class="subtitulo">{T["subtitulo"]}</div></div></div>'
    f'<div class="controles">'
    + _conmutador([(_link(tema=t), T[t], OSCURO == (t == "oscuro"), T[t]) for t in ("oscuro", "claro")])
    + _conmutador([(_link(lang=c), f"{estilo.BANDERAS[c]}<span>{c.upper()}</span>", c == IDIOMA, n)
                   for c, n in (("es", "Español"), ("en", "English"))])
    + "</div></div>", unsafe_allow_html=True)

# ── Filtros: una sola fila, arriba de todo lo que alcanzan ─────────────────────
col_pagina, col_origen, col_rubro = st.columns([2.6, 1.2, 1.2], gap="small", vertical_alignment="bottom")
with col_pagina:
    st.segmented_control(T["pagina"], T["paginas"], key="pagina", label_visibility="collapsed")
with col_origen:
    st.selectbox(T["origen"], [TODO] + META["origenes"], key="origen", help=T["ayuda_filtros"],
                 format_func=lambda o: T["todos_origenes"] if o == TODO else nombre(o, "origen"))
with col_rubro:
    st.selectbox(T["rubro"], [TODO] + META["rubros"], key="rubro",
                 format_func=lambda r: T["todos_rubros"] if r == TODO else nombre(r, "rubro"))
if st.session_state.get("pagina") in T["paginas"]:
    PAGINA = st.session_state["pagina_idx"] = T["paginas"].index(st.session_state["pagina"])
FILTROS = q.Filtros(*(None if st.session_state.get(c) in (None, TODO) else st.session_state[c] for c in ("origen", "rubro")))

# La URL sigue a lo elegido: se puede copiar y compartir
st.query_params.update({"lang": IDIOMA, "p": str(PAGINA)})
for _clave, _valor in (("o", FILTROS.origen), ("r", FILTROS.rubro)):
    if _valor:
        st.query_params[_clave] = _valor
    elif _clave in st.query_params:
        del st.query_params[_clave]

PAGINAS[PAGINA](FILTROS)
st.markdown(f'<div class="pie">{T["pie"].format(repo=REPO)}</div>', unsafe_allow_html=True)
