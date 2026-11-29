"""La marca de GlobalAIze en Streamlit: los dos temas (oscuro y claro) y el CSS que pinta la app.

Los colores de los datos son los mismos que usan el tablero de Tableau y el informe de Power BI (tableau/diseno.py):
un color sigue siempre a su categoría. El tema claro usa los pasos más oscuros de las mismas familias.
"""

import streamlit as st

TEMAS = {
    "oscuro": dict(
        papel="#040F23", tinta="#F0EEE9", secundario="#BBC5D1", tenue="#8D9AA8", eje="#8D9AA8",
        grilla="rgba(255,255,255,0.07)", vidrio="rgb(5 30 69 / .70)", borde="rgb(235 245 255 / .12)",
        canto="rgb(235 245 255 / .34)", sombra="0 8px 24px rgb(1 6 16 / .45)", acento="#1FB5E3",
        hover="#051E45", contorno="#2A3B5C", realce="#0D2C5F", codigo="rgb(2 10 26 / .55)",
        superficie="#061C40", referencia="#5C76A8", tierra="#0A2348",
        luces="radial-gradient(40% 55% at 20% 38%, rgb(34 181 225 / .17), transparent 70%),"
              "radial-gradient(40% 55% at 82% 78%, rgb(31 79 168 / .20), transparent 70%),"
              "radial-gradient(45% 35% at 52% 10%, rgb(16 52 140 / .20), transparent 70%), #040F23",
        cian="#0DA4CF", violeta="#795EC9", oliva="#A69722", azul="#4170CB", verde_azulado="#3BAB8D", magenta="#B33879",
        gris="#5E6B7D",
        escala=[[0, "#0B2E55"], [0.5, "#0DA4CF"], [1, "#8FE3FA"]], escala_con_texto=[[0, "#0B2E55"], [1, "#0DA4CF"]],
        arbol_rubro="#0A3A63", arbol_hoja="#0B6E99",
        logo="globalaize-logo-horizontal-{idioma}-dark.svg",
    ),
    "claro": dict(
        papel="#F3F1EC", tinta="#051E45", secundario="#3E4E66", tenue="#6B7A8E", eje="#6B7A8E",
        grilla="rgba(5,30,69,0.08)", vidrio="rgb(255 255 255 / .78)", borde="rgb(5 30 69 / .10)",
        canto="rgb(255 255 255 / .95)", sombra="0 8px 24px rgb(5 30 69 / .10)", acento="#1687A9",
        hover="#FFFFFF", contorno="#D3DAE4", realce="#E6EEF3", codigo="rgb(5 30 69 / .05)",
        superficie="#FBFAF8", referencia="#8A99B0", tierra="#E7E4DC",
        luces="radial-gradient(40% 55% at 20% 38%, rgb(34 181 225 / .10), transparent 70%),"
              "radial-gradient(40% 55% at 82% 78%, rgb(31 79 168 / .09), transparent 70%), #F3F1EC",
        cian="#1687A9", violeta="#5933AB", oliva="#A3940F", azul="#1B4BA9", verde_azulado="#199C7E", magenta="#A51069",
        gris="#8A96A6",
        escala=[[0, "#D6EBF2"], [0.5, "#1687A9"], [1, "#0A4458"]], escala_con_texto=[[0, "#E3F0F5"], [1, "#1687A9"]],
        arbol_rubro="#0E5A75", arbol_hoja="#1687A9",
        logo="globalaize-logo-horizontal-{idioma}.svg",
    ),
}

# Un color sigue a su categoría, en el orden fijo de la marca
COLOR_GRUPO = {"Brasil": "cian", "China": "violeta", "Unión Europea": "oliva", "Estados Unidos": "azul",
               "Áreas especiales": "verde_azulado", "Resto del mundo": "gris"}
COLOR_VIA = {"Marítima": "cian", "Camión": "violeta", "Aérea": "oliva", "Ductos": "azul", "Otras y sin informar": "gris"}

BANDERAS = {
    "es": '<svg viewBox="0 0 30 20" aria-hidden="true"><rect width="30" height="20" fill="#74ACDF"/>'
          '<rect y="6.67" width="30" height="6.66" fill="#fff"/><circle cx="15" cy="10" r="2.2" fill="#F6B40E"/></svg>',
    "en": '<svg viewBox="0 0 30 20" aria-hidden="true"><rect width="30" height="20" fill="#B22234"/>'
          + "".join(f'<rect y="{i * 20 / 13 * 2 + 20 / 13:.3f}" width="30" height="{20 / 13:.3f}" fill="#fff"/>' for i in range(6))
          + '<rect width="12" height="10.77" fill="#3C3B6E"/></svg>',
}

CSS = """
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&family=Newsreader:opsz,wght@6..72,400;6..72,500&display=swap" rel="stylesheet">
<style>
  .stApp { background: @luces; color: @tinta; }
  html, body, [class*="st-"], .stMarkdown, button, input, label {
    font-family: "IBM Plex Sans", system-ui, "Segoe UI", sans-serif;
  }
  [data-testid="stIconMaterial"] { font-family: "Material Symbols Rounded" !important; }
  header[data-testid="stHeader"], [data-testid="stDecoration"], [data-testid="stToolbar"], footer { display: none; }
  section[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] { display: none !important; }
  .block-container { padding: 0.9rem 1.6rem 0.6rem; max-width: 1480px; }
  .stMarkdown, .stMarkdown p, [data-testid="stMarkdownContainer"] { color: @tinta; }

  /* Encabezado: logo y título a la izquierda; tema e idioma a la derecha */
  .cabecera { display: flex; align-items: center; justify-content: space-between; gap: 10px 24px; flex-wrap: wrap; margin-bottom: 2px; }
  .encabezado { display: flex; align-items: center; gap: 20px; }
  .encabezado img { height: 40px; width: auto; display: block; }
  .encabezado .titulo { font-family: "Newsreader", Georgia, serif; font-weight: 500; font-size: 1.55rem; color: @tinta; line-height: 1.05; }
  .encabezado .subtitulo { color: @secundario; font-size: 0.8rem; margin-top: 3px; }
  .controles { display: flex; gap: 10px; flex-wrap: wrap; margin-left: auto; }
  .idiomas { display: inline-flex; border: 1px solid @borde; border-radius: 8px; overflow: hidden; background: @vidrio; }
  .idiomas a { display: inline-flex; align-items: center; gap: 7px; padding: 6px 12px; color: @tinta !important;
               text-decoration: none !important; font-size: 0.86rem; border: 1px solid transparent; }
  .idiomas a + a { border-left-color: @borde; }
  .idiomas a.activo { color: @acento !important; border-color: @acento; border-radius: 8px; }
  .idiomas svg { width: 20px; height: 14px; border-radius: 2px; box-shadow: 0 0 0 1px rgb(0 0 0 / .15); flex: none; }

  /* Controles de Streamlit con los colores del tema elegido (puede no ser el del sistema) */
  [data-testid="stWidgetLabel"] p { color: @secundario; font-size: 0.78rem; }
  [data-testid="stButtonGroup"] button { background: @vidrio !important; color: @tinta !important; border-color: @borde !important; }
  [data-testid="stButtonGroup"] button[aria-checked="true"] { color: @acento !important; border-color: @acento !important; }
  [data-testid="stButtonGroup"] button p { color: inherit; font-size: 0.9rem; }
  [data-testid="stButtonGroup"] > div { flex-wrap: wrap; row-gap: 4px; }
  [data-testid="stSelectbox"] div[role="group"] { background: @vidrio !important; border-color: @borde !important; color: @tinta !important; }
  [data-testid="stSelectbox"] input { color: @tinta !important; -webkit-text-fill-color: @tinta; caret-color: @tinta; }
  [data-testid="stSelectbox"] div[role="group"] svg, [data-testid="stTooltipIcon"] svg { color: @secundario !important; }
  [role="listbox"], [role="listbox"] [role="option"] { background: @hover !important; color: @tinta !important; }
  [role="listbox"] [role="option"]:hover, [role="listbox"] [role="option"][aria-selected="true"] { background: @realce !important; }
  [data-testid="stTooltipContent"] { background: @hover; color: @tinta; }
  [data-testid="stPopoverBody"] { background: @hover !important; color: @tinta; border: 1px solid @contorno; min-width: min(640px, 92vw); }
  [data-testid="stDownloadButton"] button { background: transparent; color: @tinta; border-color: @contorno; font-size: 0.82rem; }
  [data-testid="stDownloadButton"] button:hover { border-color: @acento; color: @acento; }

  /* Vidrio de la marca: tinte, desenfoque, canto de luz fino, sombra suave y radio 14 */
  .vidrio, [class*="st-key-panel_"] {
    position: relative; background: @vidrio;
    -webkit-backdrop-filter: blur(36px) saturate(120%); backdrop-filter: blur(36px) saturate(120%);
    border: 1.5px solid @borde; border-radius: 14px; box-shadow: @sombra;
  }
  .vidrio::before {
    content: ""; position: absolute; inset: -1.5px; border-radius: 14px; padding: 1.5px; pointer-events: none;
    background: linear-gradient(135deg, @canto, transparent 28%, transparent 72%, @canto);
    -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
    -webkit-mask-composite: xor; mask-composite: exclude;
  }

  /* Tarjetas de cifras */
  .tarjetas { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin-bottom: 14px; }
  .tarjeta { padding: 11px 16px 10px; min-width: 0; }
  .tarjeta .rotulo { color: @secundario; font-size: 0.76rem; font-weight: 500; }
  .tarjeta .valor { color: @tinta; font-size: 1.6rem; font-weight: 600; line-height: 1.3; margin: 1px 0 0; white-space: nowrap;
                    overflow: hidden; text-overflow: ellipsis; }
  .tarjeta .valor.texto { font-size: 1.18rem; line-height: 1.76; display: flex; align-items: baseline; }
  .tarjeta .valor .nombre { overflow: hidden; text-overflow: ellipsis; min-width: 0; }
  .tarjeta .valor .peso { color: @secundario; font-weight: 500; margin-left: 7px; flex: none; }
  .tarjeta .nota { color: @tenue; font-size: 0.74rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

  /* Paneles: título de la marca, contexto, leyenda y, arriba a la derecha, el botón de SQL y datos */
  [class*="st-key-panel_"] { padding: 12px 14px 8px; gap: 0.3rem; }
  .p-titulo { font-family: "Newsreader", Georgia, serif; font-weight: 500; font-size: 1.14rem; color: @tinta; line-height: 1.2;
              padding-right: 104px; }
  .p-contexto { color: @tenue; font-size: 0.77rem; margin-top: 2px; line-height: 1.35; }
  .p-contexto b { color: @secundario; font-weight: 500; }
  .leyenda { display: flex; flex-wrap: wrap; gap: 3px 14px; margin-top: 5px; color: @secundario; font-size: 0.75rem; }
  .leyenda span { display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; }
  .leyenda i { display: inline-block; width: 10px; height: 10px; border-radius: 2px; flex: none; }
  .leyenda i.linea { height: 2px; width: 14px; border-radius: 1px; }
  [class*="st-key-panel_"] > [data-testid="stElementContainer"]:first-child { margin-bottom: 4px; }
  [class*="st-key-sql_"] { position: absolute; top: 9px; right: 12px; width: auto !important; z-index: 2; }
  [class*="st-key-sql_"] button { background: transparent !important; border: 1px solid @borde !important; color: @secundario !important;
                                  min-height: 0 !important; padding: 1px 8px !important; border-radius: 7px; }
  [class*="st-key-sql_"] button:hover { border-color: @acento !important; color: @acento !important; }
  [class*="st-key-sql_"] button p { font-size: 0.72rem !important; color: inherit; }
  [class*="st-key-sql_"] button svg { width: 12px; height: 12px; }
  .sql-nota { color: @secundario; font-size: 0.8rem; margin-bottom: 6px; }
  div.sql { background: @codigo; color: @tinta; border: 1px solid @contorno; border-radius: 8px; padding: 10px 12px; margin: 0 0 10px;
            font-family: "IBM Plex Mono", Consolas, monospace; font-size: 0.76rem; line-height: 1.5; white-space: pre; overflow-x: auto; }
  div.sql b { color: @acento; font-weight: 500; }
  .tabla { max-height: 250px; overflow: auto; border: 1px solid @contorno; border-radius: 8px; margin-bottom: 8px; }
  .tabla table { width: 100%; border-collapse: collapse; font-size: 0.76rem; color: @tinta; white-space: nowrap; }
  .tabla th { position: sticky; top: 0; background: @hover; color: @secundario; font-weight: 600; text-align: left; }
  .tabla td, .tabla th { padding: 4px 10px; border-bottom: 1px solid @contorno; }
  .tabla td.n, .tabla th.n { text-align: right; font-variant-numeric: tabular-nums; }

  /* Método */
  .metodo { padding-bottom: 10px; }
  .metodo .bloque { margin-top: 12px; }
  .metodo .bloque > b { display: block; color: @acento; font-size: 0.72rem; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; }
  .metodo .bloque span { color: @tinta; font-size: 0.9rem; line-height: 1.5; }
  .metodo a, .pie a { color: @acento; }
  .metodo code { background: @codigo; color: @tinta; padding: 1px 5px; border-radius: 4px; font-family: "IBM Plex Mono", Consolas, monospace;
                 font-size: 0.8rem; }
  .pie { color: @tenue; font-size: 0.78rem; margin: 6px 0 0; line-height: 1.5; }
  .aviso { color: @secundario; font-size: 0.9rem; padding: 28px 4px; }

  /* El gráfico no trae marco propio: el panel ya es el vidrio */
  [data-testid="stPlotlyChart"] { background: transparent; }

  @media (max-width: 900px) {
    .block-container { padding: 0.6rem 0.8rem 0.4rem; }
    .tarjetas { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .encabezado img { height: 28px; } .encabezado .titulo { font-size: 1.2rem; }
    .tarjeta .valor { font-size: 1.25rem; } .tarjeta .valor.texto { font-size: 1rem; }
  }
</style>
"""


def aplicar(colores: dict) -> None:
    """Escribe el CSS con los colores del tema elegido."""
    # Sin renglones en blanco: en Markdown un renglón vacío cierra el bloque HTML y el resto del CSS saldría como texto
    css = "\n".join(linea for linea in CSS.splitlines() if linea.strip())
    for clave, valor in sorted(colores.items(), key=lambda kv: -len(kv[0])):
        if isinstance(valor, str):
            css = css.replace("@" + clave, valor)
    st.markdown(css, unsafe_allow_html=True)
