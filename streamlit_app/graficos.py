"""Los gráficos del tablero, en Plotly, con la marca de GlobalAIze.

Reglas que siguen todos: marcas finas (barras de hasta 22 px con la punta redondeada, líneas de 2 px, áreas como un velo),
grilla lisa y discreta, un solo eje por gráfico, el texto siempre en los tonos de texto (nunca en el color de la serie),
etiquetas solo donde suman y el detalle en la descripción emergente. Los colores siguen a su categoría, no a su posición.
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

FUENTE = "IBM Plex Sans, Segoe UI, sans-serif"
C: dict = {}
ES = True


def configurar(colores: dict, castellano: bool) -> None:
    """Fija el tema (claro u oscuro) y el idioma de los números para todos los gráficos de la corrida."""
    global C, ES
    C, ES = colores, castellano


# ── Formatos ───────────────────────────────────────────────────────────────────
def num(v: float, dec: int = 1) -> str:
    s = f"{v:,.{dec}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".") if ES else s


def pct(v: float, dec: int = 1) -> str:
    return f"{num(v * 100, dec)} %" if ES else f"{num(v * 100, dec)}%"


def con_signo(v: float, dec: int = 1) -> str:
    return ("+" if v >= 0 else "−") + num(abs(v), dec)


def flecha(v: float, dec: int = 1) -> str:
    return ("▲ " if v >= 0 else "▼ ") + pct(abs(v), dec)


def rgba(hexa: str, alfa: float) -> str:
    h = hexa.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{alfa})"


def _mezcla(desde: str, hasta: str, t: float) -> str:
    """El color que queda a la fracción t del camino entre dos colores."""
    a, b = desde.lstrip("#"), hasta.lstrip("#")
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) + (int(b[i:i + 2], 16) - int(a[i:i + 2], 16)) * t):02X}" for i in (0, 2, 4))


def tinta_sobre(hexa: str) -> str:
    """Texto blanco o casi negro, el que más contraste tenga sobre ese relleno."""
    h = hexa.lstrip("#")
    canales = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in canales]
    luminancia = 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    return "#FFFFFF" if (1.05 / (luminancia + 0.05)) >= ((luminancia + 0.05) / 0.07) else "#06132B"


# ── Base común ─────────────────────────────────────────────────────────────────
def _base(fig: go.Figure, alto: int, margen: dict | None = None, unificado: bool = False) -> go.Figure:
    fig.update_layout(
        template="none", height=alto, margin=margen or dict(l=4, r=8, t=6, b=4),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FUENTE, color=C["tinta"], size=12),
        showlegend=False, dragmode=False, separators=",." if ES else ".,",
        hovermode="x unified" if unificado else "closest",
        hoverlabel=dict(bgcolor=C["hover"], bordercolor=C["contorno"], font=dict(color=C["tinta"], family=FUENTE, size=12)),
        uniformtext=dict(mode="hide", minsize=9),
    )
    eje = dict(zeroline=False, showline=False, ticks="", tickfont=dict(color=C["tenue"], size=11), fixedrange=True, automargin=True)
    fig.update_xaxes(showgrid=False, **eje)
    fig.update_yaxes(showgrid=True, gridcolor=C["grilla"], gridwidth=1, **eje)
    return fig


def _grosor(cantidad: int, alto_util: float, tope: float = 16.0) -> float:
    """Fracción del lugar de cada barra que ocupa la barra, para que nunca pase del grosor tope."""
    lugar = alto_util / max(cantidad, 1)
    return max(0.03, min(0.66, tope / lugar))


# ── Barras ─────────────────────────────────────────────────────────────────────
def _apagar(colores: list[str], claves: list[str], resaltado: str | None) -> list[str]:
    """Lo no elegido, en el mismo color pero casi transparente. La transparencia va en el color y no en marker.opacity:
    con una lista de opacidades y etiquetas de texto, Plotly deja de avisar los clics sobre las barras."""
    return [c if resaltado in (None, k) else rgba(c, 0.3) for c, k in zip(colores, claves)]


def barras(nombres: list[str], valores: list[float], etiquetas: list[str], colores: list[str], claves: list[str],
           detalle: list[str], alto: int, resaltado: str | None = None) -> go.Figure:
    """Ranking de barras horizontales: el nombre a la izquierda, el valor en la punta y lo no elegido, apagado.

    La barra más larga llega hasta el borde del gráfico y las etiquetas se escriben en el margen derecho, que mide lo que
    pide la etiqueta más larga: así entran igual en un panel ancho que en la pantalla de un teléfono."""
    fig = go.Figure(go.Bar(
        x=valores, y=nombres, orientation="h", width=_grosor(len(nombres), alto - 16),
        marker=dict(color=_apagar(colores, claves, resaltado), cornerradius=4, line=dict(width=0)),
        text=etiquetas, textposition="outside", textfont=dict(color=C["tinta"], size=11), cliponaxis=False,
        customdata=list(zip(claves, detalle)), hovertemplate="<b>%{customdata[1]}</b><br>%{y}<extra></extra>"))
    _base(fig, alto, dict(l=4, r=12 + round(6.1 * max((len(e) for e in etiquetas), default=0)), t=10, b=2))
    fig.update_xaxes(visible=False, range=[0, max(valores, default=1)])
    fig.update_yaxes(showgrid=False, autorange="reversed", tickfont=dict(color=C["tinta"], size=11.5), ticksuffix="  ")
    return fig


def barras_divergentes(nombres: list[str], valores: list[float], etiquetas: list[str], claves: list[str], detalle: list[str],
                       alto: int, resaltado: str | None = None) -> go.Figure:
    """Barras a un lado y al otro del cero: un tono para lo que subió y otro para lo que bajó."""
    colores = [C["cian"] if v >= 0 else C["magenta"] for v in valores]
    fig = go.Figure(go.Bar(
        x=valores, y=nombres, orientation="h", width=_grosor(len(nombres), alto - 16, 14),
        marker=dict(color=_apagar(colores, claves, resaltado), cornerradius=4, line=dict(width=0)),
        text=etiquetas, textposition="outside", textfont=dict(color=C["tinta"], size=11), cliponaxis=False,
        customdata=list(zip(claves, detalle)), hovertemplate="<b>%{customdata[1]}</b><br>%{y}<extra></extra>"))
    _base(fig, alto, dict(l=4, r=6, t=10, b=2))
    arriba, abajo = max(max(valores, default=0), 0), min(min(valores, default=0), 0)
    largo = (arriba - abajo) or 1
    fig.update_xaxes(visible=False, range=[abajo - largo * 0.2, arriba + largo * 0.2])
    fig.update_yaxes(showgrid=False, autorange="reversed", tickfont=dict(color=C["tinta"], size=11.5), ticksuffix="  ")
    fig.add_vline(x=0, line=dict(color=C["eje"], width=1))
    return fig


# ── Series de tiempo ───────────────────────────────────────────────────────────
def evolucion(df: pd.DataFrame, hitos: list[tuple[str, str]], nombre_mes: str, nombre_media: str, alto: int) -> go.Figure:
    """Área mensual (un velo del color de la serie) con la media móvil de 12 meses encima y los hitos marcados."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df["fecha"], y=df["fob_mil_m"], name=nombre_mes, mode="lines",
                             line=dict(color=C["cian"], width=1.5, shape="spline", smoothing=0.3),
                             fill="tozeroy", fillcolor=rgba(C["cian"], 0.16), hovertemplate="%{y:.2f}"))
    fig.add_trace(go.Scatter(x=df["fecha"], y=df["media_movil_12m"], name=nombre_media, mode="lines",
                             line=dict(color=C["tinta"], width=2), hovertemplate="%{y:.2f}"))
    _base(fig, alto, dict(l=4, r=10, t=8, b=4), unificado=True)
    fig.update_xaxes(dtick="M12", tickformat="%Y", hoverformat="%m/%Y", ticklabelmode="period")
    # Un quinto de aire arriba de los datos: ahí van los nombres de los hitos, sin pisar la serie
    fig.update_yaxes(range=[0, max(df["fob_mil_m"].max(), 0.001) * 1.2], nticks=5)
    for fecha, nombre in hitos:
        fig.add_shape(type="line", x0=fecha, x1=fecha, yref="paper", y0=0, y1=1, line=dict(color=C["referencia"], width=1, dash="dot"))
        fig.add_annotation(x=fecha, yref="paper", y=1.0, text=nombre, showarrow=False, xanchor="left", yanchor="top", xshift=4,
                           font=dict(color=C["secundario"], size=10.5))
    return fig


def area(df: pd.DataFrame, x: str, y: str, color: str, alto: int, decimales: int = 0) -> go.Figure:
    """Una sola serie en el tiempo: no lleva leyenda, la nombra el título del panel."""
    fig = go.Figure(go.Scatter(x=df[x], y=df[y], mode="lines", line=dict(color=color, width=1.5),
                               fill="tozeroy", fillcolor=rgba(color, 0.16), hovertemplate=f"%{{y:,.{decimales}f}}<extra></extra>"))
    _base(fig, alto, dict(l=4, r=10, t=8, b=4), unificado=True)
    fig.update_xaxes(dtick="M12", tickformat="%Y", hoverformat="%m/%Y", ticklabelmode="period")
    fig.update_yaxes(rangemode="tozero", nticks=5)
    return fig


def lineas(tabla: pd.DataFrame, colores: dict[str, str], alto: int) -> go.Figure:
    """Una línea por columna, con el punto y el valor solo en el último dato."""
    fig = go.Figure()
    ultimo = tabla.index[-1]
    for serie in tabla.columns:
        fig.add_trace(go.Scatter(x=list(tabla.index), y=tabla[serie], name=serie, mode="lines",
                                 line=dict(color=colores[serie], width=2), hovertemplate="%{y:.1%}"))
        fig.add_trace(go.Scatter(x=[ultimo], y=[tabla[serie].iloc[-1]], mode="markers+text", hoverinfo="skip",
                                 marker=dict(color=colores[serie], size=9, line=dict(color=C["superficie"], width=2)),
                                 text=[pct(tabla[serie].iloc[-1], 0)], textposition="middle right",
                                 textfont=dict(color=C["tinta"], size=11), cliponaxis=False))
    _base(fig, alto, dict(l=4, r=44, t=8, b=4), unificado=True)
    # Un poco de aire a los costados, y el eje pegado a los datos: en una línea lo que se lee es el cambio, no la altura
    fig.update_xaxes(type="category", range=[-0.3, len(tabla.index) - 0.7])
    fig.update_yaxes(tickformat=".0%", nticks=5)
    return fig


def multiples(df: pd.DataFrame, por: str, orden: list[tuple[str, str]], alto: int, resaltado: str | None = None) -> go.Figure:
    """Un gráfico chico por serie, todos con el mismo eje de tiempo y cada uno con su escala."""
    columnas = 3
    filas = -(-len(orden) // columnas)
    fig = make_subplots(rows=filas, cols=columnas, shared_xaxes=True, vertical_spacing=0.2, horizontal_spacing=0.07,
                        subplot_titles=[titulo for _, titulo in orden])
    for i, (clave, _) in enumerate(orden):
        serie = df[df[por] == clave]
        tono = C["cian"] if resaltado in (None, clave) else C["gris"]
        fig.add_trace(go.Scatter(x=serie["fecha"], y=serie["fob_m"], mode="lines", line=dict(color=tono, width=1.5),
                                 fill="tozeroy", fillcolor=rgba(tono, 0.16), hovertemplate="%{y:,.0f}<extra></extra>"),
                      row=i // columnas + 1, col=i % columnas + 1)
    _base(fig, alto, dict(l=4, r=8, t=22, b=4), unificado=True)
    fig.update_xaxes(dtick="M24", tickformat="%y", hoverformat="%m/%Y", tickfont=dict(size=10))
    fig.update_yaxes(rangemode="tozero", nticks=3, tickfont=dict(size=10))
    for nota in fig.layout.annotations:      # los títulos de cada gráfico, a la izquierda y en el tono del texto
        nota.update(font=dict(color=C["tinta"], size=11.5, family=FUENTE), xanchor="left", x=nota.x - (1 - 0.07 * (columnas - 1)) / columnas / 2)
    return fig


# ── Partes de un todo ──────────────────────────────────────────────────────────
def apiladas(tabla: pd.DataFrame, colores: dict[str, str], alto: int) -> go.Figure:
    """Columnas apiladas al 100 %, separadas por un hilo del color del fondo. El porcentaje va adentro solo si entra."""
    fig = go.Figure()
    for serie in tabla.columns:
        valores = tabla[serie].fillna(0)
        fig.add_trace(go.Bar(
            x=[str(a) for a in tabla.index], y=valores, name=serie, width=0.5,
            marker=dict(color=colores[serie], line=dict(color=C["superficie"], width=2)),
            text=[pct(v, 0) if v >= 0.08 else "" for v in valores], textposition="inside", insidetextanchor="middle",
            textfont=dict(color=tinta_sobre(colores[serie]), size=10.5), textangle=0, constraintext="none",
            hovertemplate="%{y:.1%}"))
    _base(fig, alto, dict(l=4, r=8, t=16, b=4), unificado=True)
    fig.update_layout(barmode="stack")
    fig.update_xaxes(type="category")
    fig.update_yaxes(tickformat=".0%", range=[0, 1], dtick=0.25)
    return fig


def calor(valores: pd.DataFrame, textos: pd.DataFrame, detalle: pd.DataFrame, alto: int, margen_izquierdo: int = 4) -> go.Figure:
    """Matriz de calor de un solo tono: más valor, más intenso. Las celdas van separadas por un hilo del fondo."""
    tope = float(valores.max().max()) or 1.0
    (_, desde), (_, hasta) = C["escala_con_texto"]
    fig = go.Figure(go.Heatmap(
        z=valores.values, x=list(valores.columns), y=list(valores.index), colorscale=C["escala_con_texto"], zmin=0, zmax=tope,
        xgap=2, ygap=2, showscale=False, hoverongaps=False,
        customdata=detalle.values, hovertemplate="<b>%{customdata}</b><br>%{y} · %{x}<extra></extra>"))
    # El número de cada celda va en blanco o en casi negro, el que mejor se lea sobre el tono de esa celda
    xs, ys, ts, tintas = [], [], [], []
    for fila in valores.index:
        for columna in valores.columns:
            v = valores.at[fila, columna]
            if pd.isna(v):
                continue
            xs.append(columna)
            ys.append(fila)
            ts.append(textos.at[fila, columna])
            tintas.append(tinta_sobre(_mezcla(desde, hasta, max(0.0, min(1.0, v / tope)))))
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="text", text=ts, textfont=dict(color=tintas, size=11.5, weight=500), hoverinfo="skip"))
    _base(fig, alto, dict(l=margen_izquierdo, r=4, t=4, b=4))
    fig.update_xaxes(side="top", type="category", tickfont=dict(color=C["secundario"], size=11))
    fig.update_yaxes(showgrid=False, autorange="reversed", type="category", tickfont=dict(color=C["tinta"], size=11.5), ticksuffix="  ")
    return fig


def arbol(df: pd.DataFrame, nombre_rubro, nombre_capitulo, alto: int, resaltado: str | None = None) -> go.Figure:
    """Mapa de árbol de rubros y capítulos en un solo tono: el tamaño ya dice cuánto pesa cada uno."""
    ids, etiquetas, padres, valores, colores, textos, detalle = [], [], [], [], [], [], []
    for rubro, grupo in df.groupby("rubro", sort=False):
        vivo = resaltado in (None, rubro)
        ids.append(f"r:{rubro}")
        etiquetas.append(nombre_rubro(rubro))
        padres.append("")
        valores.append(grupo["fob_mil_m"].sum())
        colores.append(C["arbol_rubro"] if vivo else rgba(C["arbol_rubro"], 0.35))
        textos.append(pct(grupo["peso"].sum()))
        detalle.append(f"{num(grupo['fob_mil_m'].sum(), 2)} · {pct(grupo['peso'].sum())}")
        for fila in grupo.itertuples():
            ids.append(f"c:{rubro}:{fila.capitulo}")
            etiquetas.append(nombre_capitulo(fila.capitulo))
            padres.append(f"r:{rubro}")
            valores.append(fila.fob_mil_m)
            colores.append(C["arbol_hoja"] if vivo else rgba(C["arbol_hoja"], 0.3))
            textos.append(pct(fila.peso))
            detalle.append(f"{num(fila.fob_mil_m, 2)} · {pct(fila.peso)}")
    fig = go.Figure(go.Treemap(
        ids=ids, labels=etiquetas, parents=padres, values=valores, branchvalues="total", sort=True,
        marker=dict(colors=colores, line=dict(color=C["superficie"], width=2), pad=dict(t=20, l=3, r=3, b=3)),
        text=textos, texttemplate="%{label}<br>%{text}", textfont=dict(color="#FFFFFF", size=11.5, family=FUENTE),
        customdata=detalle, hovertemplate="<b>%{customdata}</b><br>%{label}<extra></extra>",
        pathbar=dict(visible=True, thickness=18, textfont=dict(color=C["tinta"], size=11)), tiling=dict(pad=2), maxdepth=2))
    _base(fig, alto, dict(l=0, r=0, t=2, b=0))
    return fig


def mapa(df: pd.DataFrame, nombres: list[str], detalle: list[str], alto: int, resaltado: str | None = None) -> go.Figure:
    """Mapa coroplético de un solo tono, sin capas de base: solo los países, sobre el vidrio."""
    elegido = [i for i, o in enumerate(df["origen"]) if o == resaltado]
    fig = go.Figure(go.Choropleth(
        locations=df["iso3"], z=df["fob_mil_m"], locationmode="ISO-3", colorscale=C["escala"], zmin=0,
        marker=dict(line=dict(color=C["superficie"], width=0.6)),
        selectedpoints=elegido or None, unselected=dict(marker=dict(opacity=0.35)),
        colorbar=dict(thickness=7, len=0.55, x=0.01, xanchor="left", y=0.08, yanchor="bottom", outlinewidth=0,
                      tickfont=dict(color=C["tenue"], size=10), nticks=4),
        customdata=list(zip(df["origen"], nombres, detalle)), hovertemplate="<b>%{customdata[2]}</b><br>%{customdata[1]}<extra></extra>"))
    _base(fig, alto, dict(l=0, r=0, t=0, b=0))
    fig.update_geos(projection_type="natural earth", showframe=False, showcoastlines=False, showcountries=False, showocean=False,
                    showlakes=False, showland=True, landcolor=C["tierra"], bgcolor="rgba(0,0,0,0)", lataxis_range=[-56, 82],
                    lonaxis_range=[-170, 180])
    return fig


# ── Dos series con la misma escala ─────────────────────────────────────────────
def columnas_y_linea(df: pd.DataFrame, x: str, columnas: str, linea: str, nombres: tuple[str, str], alto: int) -> go.Figure:
    """Columnas y línea sobre un único eje. La línea se rotula solo donde supera a las columnas: es lo que el panel muestra."""
    categorias = [str(v) for v in df[x]]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=categorias, y=df[columnas], name=nombres[0], width=0.42,
                         marker=dict(color=C["cian"], cornerradius=4, line=dict(width=0)), hovertemplate="%{y:.1f}"))
    fig.add_trace(go.Scatter(x=categorias, y=df[linea], name=nombres[1], mode="lines+markers+text",
                             line=dict(color=C["magenta"], width=2),
                             marker=dict(color=C["magenta"], size=9, line=dict(color=C["superficie"], width=2)),
                             text=[num(v, 1) if v > c else "" for v, c in zip(df[linea], df[columnas])], textposition="top center",
                             textfont=dict(color=C["tinta"], size=10.5), cliponaxis=False, hovertemplate="%{y:.1f}"))
    _base(fig, alto, dict(l=4, r=10, t=18, b=4), unificado=True)
    fig.update_xaxes(type="category")
    fig.update_yaxes(rangemode="tozero", nticks=5)
    return fig
