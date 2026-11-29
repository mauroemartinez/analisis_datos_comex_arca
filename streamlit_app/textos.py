"""Textos del tablero en castellano y en inglés, y los nombres en inglés de lo que viene en castellano en los datos."""

TEXTOS = {
    "es": {
        "titulo": "Importaciones de Argentina",
        "subtitulo": "2019 a 2026, con los datos abiertos de ARCA",
        "oscuro": "Oscuro", "claro": "Claro",
        "paginas": ["Panorama", "Orígenes", "Productos", "Logística", "Método"],
        "pagina": "Página", "origen": "Origen", "rubro": "Rubro",
        "todos_origenes": "Todos los orígenes", "todos_rubros": "Todos los rubros",
        "ayuda_filtros": "Los dos filtros valen para todas las páginas. Un gráfico que compara orígenes (o rubros) no se filtra por "
                         "esa dimensión: resalta lo elegido. También se puede elegir con un clic en una barra o en el mapa.",
        "sql_y_datos": "SQL y datos", "sql_nota": "La consulta que arma este panel, tal como se corre en DuckDB sobre el resumen:",
        "descargar": "Descargar CSV", "sin_datos": "No hay datos para lo elegido.",
        "mil_m": "mil M", "millones": "M", "usd": "US$",
        "meses": ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"],
        "a": "a", "en": "en", "de": "de",
        # Tarjetas
        "k_importado": "Importado en los últimos 12 meses", "k_variacion": "Contra los 12 meses anteriores",
        "k_origen": "Principal origen", "k_origen_elegido": "Origen elegido", "k_rubro": "Principal rubro", "k_rubro_elegido": "Rubro elegido",
        "k_nota_peso": "de lo importado en los últimos 12 meses", "k_sin_anterior": "sin datos en los 12 meses anteriores",
        # Panorama
        "t_evolucion": "Importaciones por mes", "c_evolucion": "Miles de millones de dólares FOB",
        "s_mes": "Mes", "s_media": "Media móvil de 12 meses",
        "t_origenes": "De dónde viene", "c_origenes": "Los 12 orígenes principales, últimos 12 meses",
        "t_rubros": "Qué se compra", "c_rubros": "Los 7 rubros principales, últimos 12 meses",
        "t_vias": "Cómo llega", "c_vias": "Vía de transporte, por FOB de los últimos 12 meses",
        # Orígenes
        "t_mapa": "El mapa de los proveedores", "c_mapa": "FOB por país de origen, en miles de millones de dólares, {ventana}",
        "t_cambio": "Quién ganó y quién perdió peso", "c_cambio": "Cambio del peso de cada origen, en puntos: últimos 12 meses contra {base}",
        "t_grupos": "El peso de los socios principales", "c_grupos": "Parte del FOB de cada año",
        "t_multiples_origen": "Cómo evolucionó cada origen",
        "c_multiples": "FOB por mes, en millones de dólares. Cada gráfico tiene su propia escala.",
        # Productos
        "t_arbol": "Qué importa Argentina", "c_arbol": "Rubros y capítulos por FOB, {ventana}. Un clic en un rubro lo agranda.",
        "t_matriz": "A quién se le compra cada cosa", "c_matriz": "Peso de cada grupo de origen dentro de cada rubro, últimos 12 meses",
        "t_subas": "Qué creció y qué cayó", "c_subas": "Los capítulos de más valor: {ventana} contra los 12 meses anteriores",
        "t_multiples_rubro": "Cómo evolucionó cada rubro",
        # Logística
        "t_vias_anio": "Cómo llega la mercadería", "c_vias_anio": "Peso de cada vía en el FOB de cada año",
        "t_region_via": "Cada región, por su vía", "c_region_via": "Peso de cada vía en lo que llega de cada región, últimos 12 meses",
        "t_calendario": "Estacionalidad", "c_calendario": "FOB de cada mes, en miles de millones de dólares",
        "t_item": "Cuánto vale cada ítem", "c_item": "FOB medio por ítem de despacho, en dólares, últimos 12 meses",
        "c_item_ductos": "Sin ductos: {valor} por ítem.",
        # Método
        "t_metodo": "Cómo se armó este tablero",
        "t_energia": "Por qué no está la energía eléctrica", "c_energia": "Miles de millones de dólares por año",
        "s_combustibles": "Combustibles, en el tablero", "s_electrica": "Energía eléctrica declarada, excluida",
        "t_cobertura": "Cobertura de la base", "c_cobertura": "Ítems de despacho por mes, en miles",
        "t_modelo": "El dato que lee esta app",
        "modelo": "Una sola tabla, `importaciones`, de {filas} filas: una por mes, capítulo, país de origen y vía de transporte. "
                  "Pesa {mb} MB en Parquet y DuckDB la consulta en memoria; cada panel es una consulta SQL que se puede ver con "
                  "el botón **SQL y datos**.",
        "metodo": [
            ("La fuente", "Los despachos de importación que publica ARCA como datos abiertos, mes a mes. Cada despacho trae sus "
                          "ítems y, por cada ítem, una fila por concepto de arancel."),
            ("El proceso", "De {fuente} millones de filas a {items} millones de ítems (el FOB se repite en cada concepto: se cuenta "
                           "una vez por ítem), y de ahí a un resumen de {filas} filas por mes, capítulo, origen y vía. Todo con "
                           "DuckDB, en menos de dos minutos."),
            ("Qué mide", "Valor FOB en dólares, de {desde} a {hasta}. No es la estadística oficial de comercio exterior: el INDEC "
                         "mide a valor CIF y con otra cobertura, así que los totales no coinciden."),
            ("Qué quedó afuera", "2018 (le faltan meses en la fuente) y la energía eléctrica: {e_items} ítems declaran "
                                 "USD {e_fob} mil millones, con ítems repetidos por más de lo que la interconexión puede "
                                 "transportar. Dejarlos adentro duplicaba el peso de los combustibles."),
            ("Cómo leerlo", "Capítulo es el par de dígitos inicial de la posición NCM; los rubros los agrupan. Tierra del Fuego "
                            "y las zonas francas figuran como origen porque así vienen en la base: son áreas aduaneras "
                            "especiales, no países, y por eso no están en el mapa. \"Últimos 12 meses\" es siempre el último "
                            "año móvil con datos."),
            ("Los hitos", "En la evolución mensual se marcan cuatro cambios de reglas: la cuarentena (marzo de 2020), el régimen "
                          "SIRA (octubre de 2022), la devaluación y el fin de SIRA (diciembre de 2023) y la flexibilización del "
                          "cepo (abril de 2025)."),
            ("El mismo tablero, tres veces", "Este análisis está hecho también en Tableau y en Power BI, con el mismo resumen y "
                                             "las mismas cifras. Acá los cálculos son SQL; allá, expresiones LOD y medidas DAX. "
                                             "La comparación está en el <a href=\"{repo}#readme\" target=\"_blank\">repositorio</a>."),
        ],
        "hitos": ["Cuarentena", "SIRA", "Devaluación", "Menos cepo"],
        "pie": "Fuente: ARCA, despachos de importación (datos abiertos). Valores FOB en dólares. No incluye energía eléctrica: "
               "el motivo está en Método. Globalizate con <a href=\"https://www.globalaize.com\" target=\"_blank\">GlobalAIze</a>. "
               "Código abierto en <a href=\"{repo}\" target=\"_blank\">GitHub</a>.",
        "filtro_activo": "Filtrado por", "quitar": "Quitar filtros",
        "puntos": "puntos", "peso": "Peso", "valor": "Valor", "variacion": "Variación", "anio": "Año", "mes": "Mes",
        "todos": "Todo lo importado", "items": "ítems",
    },
    "en": {
        "titulo": "Argentina's imports",
        "subtitulo": "2019 to 2026, from ARCA's open customs data",
        "oscuro": "Dark", "claro": "Light",
        "paginas": ["Overview", "Origins", "Products", "Logistics", "Method"],
        "pagina": "Page", "origen": "Origin", "rubro": "Product group",
        "todos_origenes": "All origins", "todos_rubros": "All product groups",
        "ayuda_filtros": "Both filters apply to every page. A chart that compares origins (or product groups) is not filtered by "
                         "that dimension: it highlights the selection. You can also pick one by clicking a bar or the map.",
        "sql_y_datos": "SQL and data", "sql_nota": "The query behind this panel, as it runs in DuckDB over the summary:",
        "descargar": "Download CSV", "sin_datos": "No data for this selection.",
        "mil_m": "bn", "millones": "M", "usd": "US$",
        "meses": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
        "a": "to", "en": "in", "de": "of",
        "k_importado": "Imported in the last 12 months", "k_variacion": "Against the previous 12 months",
        "k_origen": "Top origin", "k_origen_elegido": "Selected origin", "k_rubro": "Top product group", "k_rubro_elegido": "Selected product group",
        "k_nota_peso": "of imports in the last 12 months", "k_sin_anterior": "no data in the previous 12 months",
        "t_evolucion": "Imports by month", "c_evolucion": "USD billion, FOB",
        "s_mes": "Month", "s_media": "12-month moving average",
        "t_origenes": "Where it comes from", "c_origenes": "Top 12 origins, last 12 months",
        "t_rubros": "What is bought", "c_rubros": "Top 7 product groups, last 12 months",
        "t_vias": "How it arrives", "c_vias": "Transport mode, by FOB value of the last 12 months",
        "t_mapa": "The map of suppliers", "c_mapa": "FOB value by country of origin, in USD billion, {ventana}",
        "t_cambio": "Who gained and who lost share", "c_cambio": "Change in each origin's share, in points: last 12 months against {base}",
        "t_grupos": "The share of the main partners", "c_grupos": "Share of each year's FOB value",
        "t_multiples_origen": "How each origin evolved",
        "c_multiples": "FOB value by month, in USD million. Each chart has its own scale.",
        "t_arbol": "What Argentina imports", "c_arbol": "Product groups and HS chapters by FOB value, {ventana}. Click a group to zoom in.",
        "t_matriz": "Who sells what", "c_matriz": "Share of each origin group within each product group, last 12 months",
        "t_subas": "What grew and what fell", "c_subas": "The largest HS chapters: {ventana} against the previous 12 months",
        "t_multiples_rubro": "How each product group evolved",
        "t_vias_anio": "How the goods arrive", "c_vias_anio": "Share of each transport mode in each year's FOB value",
        "t_region_via": "Each region, by its mode", "c_region_via": "Share of each mode in what arrives from each region, last 12 months",
        "t_calendario": "Seasonality", "c_calendario": "FOB value of each month, in USD billion",
        "t_item": "How much each item is worth", "c_item": "Average FOB value per customs item, in dollars, last 12 months",
        "c_item_ductos": "Pipelines excluded: {valor} per item.",
        "t_metodo": "How this dashboard was built",
        "t_energia": "Why electricity is not here", "c_energia": "USD billion per year",
        "s_combustibles": "Fuels, in the dashboard", "s_electrica": "Electricity as declared, excluded",
        "t_cobertura": "Coverage of the database", "c_cobertura": "Customs items per month, in thousands",
        "t_modelo": "The data this app reads",
        "modelo": "A single table, `importaciones`, with {filas} rows: one per month, HS chapter, country of origin and transport "
                  "mode. It weighs {mb} MB as Parquet and DuckDB queries it in memory; every panel is a SQL query you can read "
                  "with the **SQL and data** button.",
        "metodo": [
            ("The source", "The import declarations that ARCA (Argentina's customs and tax agency) publishes as open data, month "
                           "by month. Each declaration lists its items and, for each item, one row per tariff concept."),
            ("The process", "From {fuente} million rows to {items} million items (the FOB value repeats on every concept, so it is "
                            "counted once per item), and from there to a summary of {filas} rows by month, HS chapter, origin and "
                            "transport mode. All with DuckDB, in under two minutes."),
            ("What it measures", "FOB value in US dollars, from {desde} to {hasta}. It is not the official foreign trade "
                                 "statistic: INDEC measures CIF value with a different coverage, so totals do not match."),
            ("What was left out", "2018 (months are missing at the source) and electricity: {e_items} items declare "
                                  "USD {e_fob} billion, with items repeated beyond what the interconnection can carry. Keeping "
                                  "them doubled the weight of fuels."),
            ("How to read it", "A chapter is the first two digits of the tariff code (HS); product groups bundle chapters. Tierra "
                               "del Fuego and the free trade zones appear as origins because that is how the source records "
                               "them: they are special customs areas, not countries, so they are not on the map. \"Last 12 "
                               "months\" is always the latest rolling year with data."),
            ("The milestones", "The monthly chart marks four policy changes: the lockdown (March 2020), the SIRA import licensing "
                               "regime (October 2022), the devaluation and the end of SIRA (December 2023) and the easing of "
                               "currency controls (April 2025)."),
            ("The same dashboard, three times", "This analysis is also built in Tableau and in Power BI, on the same summary and "
                                                "with the same figures. Here the calculations are SQL; there, LOD expressions and "
                                                "DAX measures. The comparison is in the "
                                                "<a href=\"{repo}#readme\" target=\"_blank\">repository</a>."),
        ],
        "hitos": ["Lockdown", "SIRA", "Devaluation", "Eased controls"],
        "pie": "Source: ARCA, import declarations (open data). FOB values in US dollars. Electricity is excluded: the reason is "
               "under Method. Go global with <a href=\"https://www.globalaize.com/en/\" target=\"_blank\">GlobalAIze</a>. "
               "Open source on <a href=\"{repo}\" target=\"_blank\">GitHub</a>.",
        "filtro_activo": "Filtered by", "quitar": "Clear filters",
        "puntos": "points", "peso": "Share", "valor": "Value", "variacion": "Change", "anio": "Year", "mes": "Month",
        "todos": "All imports", "items": "items",
    },
}

# Lo que en los datos viene en castellano, en inglés. Los países salen de la columna origen_en del resumen.
RUBROS_EN = {
    "Agro y alimentos": "Agriculture and food", "Minerales": "Minerals", "Combustibles": "Fuels",
    "Químicos y farmacéuticos": "Chemicals and pharmaceuticals", "Plásticos y caucho": "Plastics and rubber",
    "Cuero, madera y papel": "Leather, wood and paper", "Textiles y calzado": "Textiles and footwear",
    "Piedra, vidrio y metales preciosos": "Stone, glass and precious metals", "Metales y sus manufacturas": "Metals and metal products",
    "Maquinaria": "Machinery", "Electrónica y equipos eléctricos": "Electronics and electrical equipment",
    "Vehículos y transporte": "Vehicles and transport", "Instrumentos y manufacturas diversas": "Instruments and miscellaneous goods",
    "Otros": "Other",
}
REGIONES_EN = {
    "Sudamérica": "South America", "Norteamérica": "North America", "Centroamérica y Caribe": "Central America and Caribbean",
    "Europa": "Europe", "Asia": "Asia", "África": "Africa", "Medio Oriente": "Middle East", "Oceanía": "Oceania",
    "Áreas especiales": "Special customs areas", "Otros": "Other",
}
GRUPOS_EN = {
    "Brasil": "Brazil", "China": "China", "Unión Europea": "European Union", "Estados Unidos": "United States",
    "Resto del mundo": "Rest of the world", "Áreas especiales": "Special areas",
}
VIAS_EN = {"Marítima": "Sea", "Camión": "Truck", "Aérea": "Air", "Ductos": "Pipelines", "Otras y sin informar": "Other and not reported"}
ORIGENES_EN = {
    "Tierra del Fuego y zonas francas": "Tierra del Fuego and free trade zones", "Argentina (reimportación)": "Argentina (reimport)",
    "Sin Dato": "Not reported",
    # Orígenes de muy poco peso que el resumen no trae con nombre en inglés (así los escribe la base)
    "Indet.(Asia)": "Unspecified (Asia)", "Indet.(Europa)": "Unspecified (Europe)", "Indet.(America)": "Unspecified (Americas)",
    "Indet.(Africa)": "Unspecified (Africa)", "Indet.(Oceania)": "Unspecified (Oceania)",
    "T Au Palest Gaza Jer": "Palestinian territories", "T V A Reino Unido Am": "British territories (Americas)",
    "T V A Reino Unido Eu": "British territories (Europe)", "T V A Reino Unido Oc": "British territories (Oceania)",
    "T V A Australia Ocea": "Australian territories (Oceania)", "T V A Nva Zelanda Oc": "New Zealand territories (Oceania)",
    "T Vinc A Espana Afr.": "Spanish territories (Africa)", "T V A Dinamarca Amer": "Danish territories (Americas)",
    "T Vinc A Francia,Afr": "French territories (Africa)", "T V A Francia (Ocean": "French territories (Oceania)",
    "T V A Francia, Amer": "French territories (Americas)", "T Vinc A Usa, Americ": "US territories (Americas)",
    "T V A Usa (Oceania)": "US territories (Oceania)",
    "Seychelles": "Seychelles", "Swazilandia": "Eswatini", "Comoras": "Comoros", "Dominica": "Dominica",
    "Maldives,Islas": "Maldives", "Sto.Tome Y Principe": "Sao Tome and Principe", "Tonga": "Tonga",
    "Cabo Verde,Islas": "Cape Verde", "Santa Lucia": "Saint Lucia", "Nauru": "Nauru", "Vanatu": "Vanuatu", "Tuvalu": "Tuvalu",
    "Micronesia,Est.Feder": "Micronesia", "Kiribati, Islas": "Kiribati", "Salomon,Islas": "Solomon Islands",
    "Islas Malvinas": "Malvinas (Falkland) Islands", "Santa Sede(Vaticano)": "Holy See (Vatican)", "Eritrea": "Eritrea",
    "Timor Oriental": "Timor-Leste", "Marshall,Islas": "Marshall Islands", "Marianas,Islas": "Northern Mariana Islands",
    "S.Vicente Y Las Gran": "Saint Vincent and the Grenadines", "Palau": "Palau", "Samoa Occidental": "Samoa",
}
# Capítulos del Sistema Armonizado, por sus dos dígitos
CAPITULOS_EN = {
    "00": "Other", "01": "Live animals", "02": "Meat", "03": "Fish and seafood", "04": "Dairy, eggs and honey",
    "05": "Other animal products", "06": "Plants and flowers", "07": "Vegetables", "08": "Fruit", "09": "Coffee, tea and spices",
    "10": "Cereals", "11": "Flours and starches", "12": "Seeds and oilseeds", "13": "Vegetable gums and resins",
    "14": "Other vegetable products", "15": "Fats and oils", "16": "Meat and fish preparations", "17": "Sugar and confectionery",
    "18": "Cocoa and chocolate", "19": "Bakery and pasta", "20": "Preserved fruit and vegetables", "21": "Miscellaneous food preparations",
    "22": "Beverages", "23": "Animal feed", "24": "Tobacco", "25": "Salt, stone and cement", "26": "Metal ores", "27": "Fuels",
    "28": "Inorganic chemicals", "29": "Organic chemicals", "30": "Pharmaceuticals", "31": "Fertilizers",
    "32": "Inks, paints and dyes", "33": "Perfumery and cosmetics", "34": "Soaps and cleaning products", "35": "Glues and enzymes",
    "36": "Explosives and fireworks", "37": "Photographic goods", "38": "Miscellaneous chemicals", "39": "Plastics", "40": "Rubber",
    "41": "Hides and leather", "42": "Leather goods", "43": "Furs", "44": "Wood", "45": "Cork", "46": "Basketware",
    "47": "Wood pulp", "48": "Paper and paperboard", "49": "Books and printed matter", "50": "Silk", "51": "Wool", "52": "Cotton",
    "53": "Other vegetable fibers", "54": "Synthetic filaments", "55": "Synthetic fibers", "56": "Wadding and cordage",
    "57": "Carpets", "58": "Special fabrics", "59": "Technical fabrics", "60": "Knitted fabrics", "61": "Knitted apparel",
    "62": "Apparel (not knitted)", "63": "Other made-up textiles", "64": "Footwear", "65": "Headgear",
    "66": "Umbrellas and walking sticks", "67": "Feathers and artificial flowers", "68": "Articles of stone and plaster",
    "69": "Ceramics", "70": "Glass", "71": "Precious stones and metals", "72": "Iron and steel", "73": "Articles of iron and steel",
    "74": "Copper", "75": "Nickel", "76": "Aluminum", "78": "Lead", "79": "Zinc", "80": "Tin", "81": "Other base metals",
    "82": "Tools", "83": "Miscellaneous metal articles", "84": "Machinery", "85": "Electronics and electrical equipment",
    "86": "Railway equipment", "87": "Vehicles and auto parts", "88": "Aircraft", "89": "Ships and boats",
    "90": "Optical, medical and measuring instruments", "91": "Clocks and watches", "92": "Musical instruments",
    "93": "Arms and ammunition", "94": "Furniture, mattresses and lighting", "95": "Toys and sports goods",
    "96": "Miscellaneous manufactures", "97": "Works of art", "98": "Special regimes", "99": "Special regimes",
}
