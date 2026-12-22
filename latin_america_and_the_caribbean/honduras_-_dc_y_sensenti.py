import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import json
    import os
    import tempfile
    import urllib.parse
    import urllib.request
    from concurrent.futures import ThreadPoolExecutor
    from pathlib import Path

    import altair as alt
    import anywidget
    import marimo as mo
    import numpy as np
    import pandas as pd
    import pyarrow as pa
    import pyogrio
    import shapely
    from lonboard import BitmapTileLayer, Map, PolygonLayer, ScatterplotLayer
    from lonboard.basemap import CartoStyle, MaplibreBasemap

    return (
        BitmapTileLayer,
        CartoStyle,
        Map,
        MaplibreBasemap,
        Path,
        PolygonLayer,
        ScatterplotLayer,
        ThreadPoolExecutor,
        alt,
        anywidget,
        json,
        mo,
        np,
        os,
        pa,
        pd,
        pyogrio,
        shapely,
        tempfile,
        urllib,
    )


@app.cell
def _(mo):
    # ---------------- ESTILO Y COMPONENTES ----------------
    # Hoja de estilo propia, dentro del cuaderno (sin archivos aparte, para poder editarlo
    # en Care Atlas). Solo se da estilo a componentes propios y al texto: los controles
    # internos de marimo no se tocan, porque cambian entre versiones.
    # Paleta: tinta #172334 · azul PNUD #006EB5 · gris #66717E · turquesa #238879 ·
    # magenta #D83B87 · naranja #E87722 · rojo #C62828 (desiertos de cuidado).
    _css = mo.Html("""
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;600;700;800&display=swap');
      :root { --tinta:#172334; --pnud:#006EB5; --gris:#66717E; --borde:#E1E4E7; --fondo-hallazgo:#EEF5FB;
              --sans:'Source Sans 3', system-ui, -apple-system, sans-serif; }
      .markdown, .markdown p, .markdown li, .markdown td, .markdown th { font-family: var(--sans); }
      .markdown p, .markdown li { font-size: 1.05rem; line-height: 1.6; color: var(--tinta); }
      .portada { background: #006EB5; color: #fff; border-radius: 0; font-family: var(--sans);
          border-bottom: 6px solid #0B3D6B; }
      .portada .cuerpo { padding: 40px 44px 34px; display: flex; gap: 48px; flex-wrap: wrap; align-items: stretch; }
      .portada .texto { flex: 1 1 440px; }
      .portada .logo { flex: 0 0 auto; align-self: center; }
      .portada .logo img { display: block; height: 104px; width: auto; }
      .portada h1 { font-family: var(--sans); font-weight: 700; color: #fff; font-size: 2.75rem; line-height: 1.1;
          letter-spacing: -0.01em; margin: 0 0 18px; }
      .portada p { font-size: 1.15rem; line-height: 1.55; max-width: 60ch; margin: 0 0 10px; color: #fff; }
      .portada .dato { flex: 0 1 260px; border-left: 1px solid rgba(255,255,255,.45); padding-left: 28px;
          display: flex; flex-direction: column; justify-content: flex-end; }
      .portada .cifra { font-size: 3.6rem; font-weight: 700; line-height: 1; letter-spacing: -0.02em; }
      .portada .cifra-txt { font-size: 1rem; line-height: 1.45; margin-top: 10px; color: #fff; }
      .portada .pie { background: #0B3D6B; padding: 12px 44px; font-size: .98rem; color: #DCE9F5; }
      @media (max-width: 640px) {
        .portada .cuerpo { padding: 28px 22px; gap: 24px; } .portada .pie { padding: 10px 22px; }
        .portada h1 { font-size: 2.1rem; }
        .portada .logo { align-self: flex-start; flex-basis: 100%; } .portada .logo img { height: 80px; }
        .portada .dato { border-left: 0; border-top: 1px solid rgba(255,255,255,.45); padding: 18px 0 0; }
      }
      .seccion { font-family: var(--sans); margin: 2.6rem 0 .4rem; }
      .seccion h2 { font-family: var(--sans); font-weight: 700; color: var(--tinta); font-size: 2rem; letter-spacing: -0.01em;
          line-height: 1.2; margin: 4px 0 6px; }
      .seccion .bajada { color: var(--gris); font-size: 1.08rem; line-height: 1.5; }
      .seccion .bajada .volver { font-style: italic; margin-left: 4px; }
      .seccion .bajada .volver a { color: #D83B87; text-decoration: underline; }
      #selector-poblacion { scroll-margin-top: 24px; }
      .subtitulo { font-family: var(--sans); font-weight: 700; font-size: 1.25rem; color: var(--tinta); margin: 4px 0 0; }
      .tarjetas { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 14px;
          font-family: var(--sans); }
      .tarjeta { background: #fff; border: 1px solid var(--borde); border-top: 3px solid var(--c, var(--tinta));
          border-radius: 4px; padding: 18px 20px 16px; }
      .tarjeta .etiqueta { font-size: .98rem; font-weight: 600; color: var(--gris); line-height: 1.3; }
      .tarjeta .valor { font-size: 2.5rem; font-weight: 800; color: var(--tinta); line-height: 1.1; margin: 6px 0 4px; }
      .tarjeta .detalle { font-size: .95rem; color: var(--gris); line-height: 1.4; }
      .hallazgo { background: var(--fondo-hallazgo); border-left: 4px solid var(--pnud); border-radius: 0 4px 4px 0;
          padding: 16px 22px; font-family: var(--sans); color: var(--tinta); }
      .hallazgo .texto { font-size: 1.12rem; line-height: 1.55; }
      .nota { font-family: var(--sans); color: var(--gris); font-size: .98rem; line-height: 1.55; }
      .lista { counter-reset: imp; list-style: none; padding: 0; margin: 0; font-family: var(--sans); }
      .lista li { counter-increment: imp; position: relative; padding: 14px 0 14px 34px;
          border-bottom: 1px solid var(--borde); font-size: 1.1rem; line-height: 1.55; color: var(--tinta); }
      .lista li::before { content: counter(imp) "."; position: absolute; left: 0; top: 14px;
          font-weight: 700; color: var(--pnud); }
      .concepto { border-left: 3px solid #C62828; padding: 2px 0 2px 18px; font-family: var(--sans); color: var(--tinta); }
      .concepto .def { font-size: 1.05rem; line-height: 1.6; margin: 10px 0 0; }
      .ecuacion { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
      .ecuacion .termino { background: rgba(23,35,52,.06); border-radius: 3px; padding: 3px 10px;
          font-weight: 600; font-size: .95rem; line-height: 1.4; }
      .ecuacion .resultado { background: rgba(198,40,40,.10); color: #A61F1F; }
      .ecuacion .op { font-size: 1.05rem; font-weight: 700; color: var(--gris); }
      .dark .ecuacion .termino { background: rgba(230,235,241,.10); }
      .dark .ecuacion .resultado { background: rgba(198,40,40,.25); color: #F2A3A3; }
      .flujo { font-family: var(--sans); color: var(--tinta); }
      .flujo .etapas { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 14px; }
      .flujo .etapa { background: #fff; border: 1px solid var(--borde); border-top: 4px solid var(--c);
          border-radius: 4px; padding: 16px 18px; }
      .flujo .paso { font-size: .85rem; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; color: var(--c); }
      .flujo h4 { font-family: var(--sans); font-size: 1.15rem; font-weight: 700; margin: 4px 0 8px; line-height: 1.3; }
      .flujo .cifra { font-size: 1rem; font-weight: 600; padding: 8px 0; border-top: 1px solid var(--borde);
          border-bottom: 1px solid var(--borde); margin-bottom: 8px; }
      .flujo ul { margin: 0; padding-left: 18px; } .flujo li { font-size: .96rem; line-height: 1.45; color: var(--gris); margin: 4px 0; }
      .flujo .flecha { text-align: center; font-size: 1.8rem; color: var(--gris); line-height: 1.4; }
      .flujo .destino { border: 1px solid #C62828; border-left: 6px solid #C62828; border-radius: 4px;
          padding: 12px 18px; font-size: 1.08rem; }
      .dark .flujo .etapa { background: #1C2430; }
      .sintesis { font-family: var(--sans); color: var(--tinta); display: grid; gap: 18px; }
      .sintesis .leyenda { display: flex; flex-wrap: wrap; gap: 6px 22px; font-size: .95rem; color: var(--gris); }
      .sintesis .leyenda i { display: inline-block; width: 13px; height: 13px; border-radius: 3px; margin-right: 7px;
          vertical-align: -1px; }
      .sintesis .ficha { border: 1px solid var(--borde); border-radius: 8px; background: #fff; }
      .sintesis .cuerpo { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); }
      .sintesis .datos { padding: 22px 26px 20px; }
      .sintesis h3 { font-family: var(--sans); font-size: 1.35rem; font-weight: 700; line-height: 1.25; margin: 0 0 16px;
          color: var(--tinta); }
      .sintesis .terr + .terr { margin-top: 18px; }
      .sintesis .fila { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; }
      .sintesis .lugar { font-size: 1.05rem; font-weight: 600; }
      .sintesis .valor { font-size: 1.7rem; font-weight: 800; line-height: 1.1; color: #C62828; white-space: nowrap; }
      .sintesis .valor small { font-size: .95rem; font-weight: 600; }
      .sintesis .grafico { position: relative; padding: 7px 0 6px; cursor: help; outline: none; }
      .sintesis .barra { display: flex; height: 14px; border-radius: 7px; overflow: hidden; background: #E3E7EC; }
      .sintesis .grafico:hover .barra, .sintesis .grafico:focus .barra { box-shadow: 0 0 0 2px var(--fondo-hallazgo), 0 0 0 3px var(--gris); }
      .sintesis .etiqueta { position: absolute; left: 0; right: 0; bottom: 100%; z-index: 20; background: #172334; color: #fff;
          border-radius: 6px; padding: 11px 14px; font-size: .95rem; line-height: 1.4; pointer-events: none;
          box-shadow: 0 4px 14px rgba(23,35,52,.25); opacity: 0; visibility: hidden; transition: opacity .12s; }
      .sintesis .grafico:hover .etiqueta, .sintesis .grafico:focus .etiqueta { opacity: 1; visibility: visible; }
      .sintesis .etiqueta b { display: block; margin-bottom: 5px; }
      .sintesis .etiqueta div { display: flex; gap: 8px; align-items: baseline; padding: 2px 0; }
      .sintesis .etiqueta i { flex: 0 0 11px; height: 11px; border-radius: 3px; }
      .sintesis .etiqueta span { flex: 1; } .sintesis .etiqueta strong { white-space: nowrap; }
      .dark .sintesis .etiqueta { border: 1px solid #55637A; }
      .sintesis .pie { font-size: .98rem; line-height: 1.45; color: var(--gris); }
      .sintesis .necesidad { background: var(--fondo-hallazgo); padding: 22px 26px 20px; border-radius: 0 7px 0 0; }
      .sintesis .rotulo { font-size: 1.05rem; font-weight: 700; color: var(--pnud); margin-bottom: 10px; }
      .sintesis .necesidad ul { list-style: none; margin: 0; padding: 0; }
      .sintesis .necesidad li { font-family: var(--sans); position: relative; padding-left: 24px; margin: 0 0 10px;
          font-size: 1.05rem; line-height: 1.5; color: var(--tinta); }
      .sintesis .necesidad li::before { content: "→"; position: absolute; left: 0; color: var(--pnud); font-weight: 700; }
      .sintesis .cuidado { border-top: 1px solid var(--borde); padding: 12px 26px; font-size: .95rem; line-height: 1.5;
          color: var(--gris); }
      .dark .sintesis .ficha { background: #1C2430; }
      .dark .sintesis .barra { background: #3A4656; }
      .dark .sintesis .valor { color: #F28B8B; }
      /* tema oscuro de marimo (no el del sistema operativo) */
      .dark { --tinta:#E6EBF1; --gris:#A9B3BF; --borde:#2D3846; --fondo-hallazgo:#14283B; --pnud:#5AA9E6; }
      .dark .tarjeta { background: #1C2430; }
    </style>
    """)

    def seccion(titulo, bajada=""):
        """Resultados del primer piloto de georreferenciación de cuidados en Honduras."""
        return mo.Html(f"<div class='seccion'><h2>{titulo}</h2>"
                       + (f"<div class='bajada'>{bajada}</div>" if bajada else "") + "</div>")

    def subtitulo(texto):
        return mo.Html(f"<div class='subtitulo'>{texto}</div>")

    def tarjetas(items):
        """Cifras destacadas. items: (etiqueta, valor, detalle, color de la línea superior)."""
        return mo.Html("<div class='tarjetas'>" + "".join(
            f"<div class='tarjeta' style='--c:{c}'><div class='etiqueta'>{e}</div>"
            f"<div class='valor'>{v}</div><div class='detalle'>{d}</div></div>"
            for e, v, d, c in items) + "</div>")

    def hallazgo(texto):
        """Interpretación de los datos, separada visualmente de las cifras."""
        return mo.Html(f"<div class='hallazgo'><div class='texto'>{texto}</div></div>")

    def nota(texto):
        return mo.Html(f"<div class='nota'>{texto}</div>")

    def barra(*elementos):
        """Controles para explorar: discretos, en una franja aparte del contenido."""
        return mo.hstack(list(elementos), justify="start", gap=2.5, align="center", wrap=True).style(
            {"background": "rgba(0,110,181,.06)", "border": "1px solid rgba(0,110,181,.15)",
             "border-radius": "6px", "padding": "10px 16px"})

    # enlace para volver al selector de población, en los subtítulos de las secciones que dependen de él
    VOLVER = ("<span class='volver'>Para cambiar la población, "
              "<a href='#selector-poblacion'>vuelva al selector</a>.</span>")

    _css
    return VOLVER, barra, hallazgo, nota, seccion, tarjetas


@app.cell
def _():
    # ---------------- NOMBRES, COLORES Y FORMATOS ----------------
    MUNICIPIOS = {"DC": "Distrito Central", "Sensenti": "Sensenti"}
    # con artículo, para usar dentro de una frase («en el Distrito Central», «en Sensenti»)
    EN = {"DC": "en el Distrito Central", "Sensenti": "en Sensenti"}
    POB = {
        "ninez": {"nombre": "Niñas y niños de 0 a 5 años", "corto": "niñas y niños de 0 a 5 años"},
        "mayores": {"nombre": "Personas adultas mayores (60 años y más)", "corto": "personas adultas mayores"},
        "discapacidad": {"nombre": "Personas con alguna discapacidad", "corto": "personas con alguna discapacidad"},
    }
    # fuentes de la oferta tal como vienen en la capa (nombres de NOMBRE_FUENTE), en el orden de
    # jerarquía del mapeo: registros sectoriales, registro comunitario y búsqueda en línea.
    # Los dos programas de SEDESOL comparten color porque cada uno atiende a una sola población.
    GRUPO_FUENTE = {
        "Secretaría de Educación": "#006EB5",
        "Alcaldía Municipal del Distrito Central": "#6CC5EA",
        "SENAF": "#D83B87",
        "SEMUJER": "#F28CB1",
        "SEDESOL, programa de personas adultas mayores": "#FFC20E",
        "SEDESOL, programa de discapacidad": "#FFC20E",
        "Cuidados comunitarios registrados en SEDESOL": "#8E44AD",
        "Google Places (búsqueda automatizada)": "#C9CED6",
    }
    # tipo de gestión del centro (viene calculado en la capa de oferta; reglas en la celda de preparación)
    GESTION = {
        "Pública": "#006EB5",
        "Privada": "#FFC20E",
        "Organización de la sociedad civil": "#8E44AD",
        "Sin información": "#C9CED6",
    }
    NOMBRE_FUENTE = {
        "Secretaría de Educación": "Secretaría de Educación",
        "Alcaldia Municipal Distrito Central": "Alcaldía Municipal del Distrito Central",
        "SENAF": "SENAF",
        "Secretaría en el Despacho de Asuntos de la Mujer (SEMUJER)": "SEMUJER",
        "Adulto Mayor SEDESOL": "SEDESOL, programa de personas adultas mayores",
        "Discapacidad SEDESOL": "SEDESOL, programa de discapacidad",
        "Cuidados comunitarios registrados SEDESOL": "Cuidados comunitarios registrados en SEDESOL",
        "Google - Web Scraping": "Google Places (búsqueda automatizada)",
    }
    BANDAS = {
        "Hasta 10 minutos": "#1B6E62",
        "De 10 a 20 minutos": "#7CC4B7",
        "De 20 a 30 minutos": "#F6C48F",
        "De 30 a 60 minutos": "#E87722",
        "Más de 60 minutos": "#8C3B0A",
        "Sin centros identificados en el municipio": "#B8BEC6",
    }
    RAMPA = ["#DCEAF6", "#A9CCE8", "#6AA6D6", "#2F78B5", "#0B3D6B"]
    GRIS = "#d9d9d9"
    DESIERTO = "#c62828"
    UMBRAL_MIN = 20

    def num(x):
        return f"{x:,.0f}".replace(",", ".")

    def pct(a, b):
        """Porcentaje con coma decimal; un decimal por debajo del 10 %."""
        if not b:
            return "–"
        v = 100 * a / b
        return (f"{v:.1f} %" if v < 10 else f"{v:.0f} %").replace(".", ",")

    def rgba(h, a=255):
        return [int(h[i:i + 2], 16) for i in (1, 3, 5)] + [a]

    return (
        BANDAS,
        DESIERTO,
        EN,
        GESTION,
        GRIS,
        GRUPO_FUENTE,
        MUNICIPIOS,
        NOMBRE_FUENTE,
        POB,
        RAMPA,
        UMBRAL_MIN,
        num,
        pct,
        rgba,
    )


@app.cell
def _(Path, ThreadPoolExecutor, json, mo, os, pa, pyogrio, tempfile, urllib):
    # ---------------- DATOS (GeoHub) ----------------
    # Tres capas publicadas en GeoHub (PNUD), solo con los campos que usa la página. Se guardan sus identificadores y no
    # sus enlaces de descarga, que llevan una firma que vence: el enlace se pide a la API
    # cada vez que se abre el cuaderno.
    GEOHUB = {
        "demanda": "970d4c64b9677e7b565eeaf7ed7b1143",   # demanda, tiempo a pie y desiertos (3 poblaciones)
        "oferta": "30441929285dd63dd7660e5cdb7174f3",    # centros de cuidado (3 poblaciones)
        "colonias": "060cc0c394de098b1ee871f086690898",  # colonias y barrios
    }
    _API = "https://geohub.data.undp.org/api/datasets"

    def _json(url):
        with urllib.request.urlopen(url, timeout=60) as r:
            return json.loads(r.read())

    # Copia local de cada capa, para no descargarla en cada visita. Se renueva sola cuando la
    # capa se actualiza en GeoHub (la fecha de actualización forma parte del nombre).
    _CACHE = Path(os.environ.get("CARE_ATLAS_CACHE", Path.home() / ".cache" / "care-atlas" / "geohub"))

    def _bytes(id_):
        """GeoHub sirve los vectores como PMTiles (geometría aproximada, para mapas) y guarda
        al lado una copia exacta en FlatGeobuf, que es la que se lee aquí."""
        props = _json(f"{_API}/{id_}")["properties"]
        ruta = _CACHE / f"{id_}_{''.join(c for c in props['updatedat'] if c.isdigit())[:14]}.fgb"
        if ruta.exists():
            return ruta.read_bytes()
        enlaces = {l["rel"]: l["href"] for l in props["links"]}
        meta = _json(enlaces["metadatajson"])["json"]
        capa = (json.loads(meta) if isinstance(meta, str) else meta)["vector_layers"][0]["id"]
        base, firma = enlaces["download"].split("?", 1)
        with urllib.request.urlopen(urllib.parse.quote(f"{base}.{capa}.fgb", safe=":/") + "?" + firma,
                                    timeout=180) as r:
            datos = r.read()
        try:  # si no se puede escribir la copia local, se sigue sin ella
            _CACHE.mkdir(parents=True, exist_ok=True)
            fd, tmp = tempfile.mkstemp(dir=_CACHE, suffix=".parcial")  # un nombre por descarga: sesiones simultáneas
            with os.fdopen(fd, "wb") as f:
                f.write(datos)
            os.replace(tmp, ruta)
        except OSError:
            pass
        return datos

    def _tabla(nombre):
        """Capa como tabla Arrow, con la geometría (WKB) en la columna `geometry`."""
        meta, t = pyogrio.read_arrow(_bytes(GEOHUB[nombre]))
        i = t.schema.get_field_index(meta["geometry_name"] or "wkb_geometry")
        campo = pa.field("geometry", t.schema.field(i).type, metadata={
            b"ARROW:extension:name": b"geoarrow.wkb",
            b"ARROW:extension:metadata": json.dumps({"crs": "EPSG:4326"}).encode(),
        })
        return t.set_column(i, campo, t.column(i)).replace_schema_metadata(None)

    with mo.status.spinner(title="Cargando los datos…",
                           subtitle="La primera vez puede tardar alrededor de medio minuto."):
        try:
            with ThreadPoolExecutor(max_workers=3) as _ex:
                capas = dict(zip(GEOHUB, _ex.map(_tabla, GEOHUB)))
            _error = None
        except Exception as e:  # sin red, GeoHub caído, dataset borrado o privado…
            _error = f"{type(e).__name__}: {e}"
    mo.stop(bool(_error), mo.md(
        f"""
        ### No fue posible cargar los datos

        Compruebe la conexión a internet y vuelva a abrir el cuaderno. Detalle técnico: `{_error}`.
        """).callout("danger"))
    return (capas,)


@app.cell
def _(NOMBRE_FUENTE, capas, np, pa, pd, shapely):
    # ---------------- PREPARACIÓN ----------------
    _MUN = {"Distrito Central": "DC", "Sensenti": "Sensenti"}

    def _df(nombre):
        return capas[nombre].drop_columns(["geometry"]).to_pandas()

    def _geom(nombre):
        return shapely.from_wkb(np.asarray(capas[nombre]["geometry"].to_pylist(), dtype=object))

    # Colonias y barrios (una fila por colonia; las de Sensenti son los barrios del casco urbano)
    colonias = _df("colonias").assign(municipio=lambda d: d["municipio"].map(_MUN))
    geom_colonias = _geom("colonias")
    _arbol = shapely.STRtree(geom_colonias)

    def _colonia(geoms):
        """Colonia que contiene cada unidad (por un punto interior); vacío si está fuera de las colonias delimitadas."""
        i, j = _arbol.query(shapely.point_on_surface(geoms), predicate="within")
        out = np.full(len(geoms), "", dtype=object)
        out[i] = colonias["colonia"].to_numpy()[j]
        return out

    # Demanda, tiempo a pie y desiertos: una tabla por población. Niñez y personas adultas
    # mayores en hexágonos (Meta/OCHA); discapacidad en segmentos censales (Censo 2013).
    _de = _df("demanda")
    _gde = _geom("demanda")
    unidades, geom_unidades, tablas_unidades = {}, {}, {}
    for _p in ("ninez", "mayores", "discapacidad"):
        _m = (_de["pob"] == _p).to_numpy()
        _d = _de[_m]
        _geo = _gde[_m]
        unidades[_p] = pd.DataFrame({
            "municipio": _d["municipio"].map(_MUN).to_numpy(),
            "personas": _d["personas"].to_numpy(dtype=float),
            "minutos": _d["minutos_centro_cercano"].to_numpy(dtype=float),
            "desierto": (_d["desierto_cuidado"] == 1).to_numpy(),
            "centro": _d["centro_cercano"].fillna("").to_numpy(),
            "colonia": _colonia(_geo),
        })
        geom_unidades[_p] = _geo
        tablas_unidades[_p] = capas["demanda"].filter(pa.array(_m))

    # Oferta: un registro por centro y población atendida. El tipo de gestión viene en la capa:
    # 1. Educación y programa de personas adultas mayores de SEDESOL: según el campo del registro.
    #    Alcaldía, SENAF y SEMUJER: públicos (instituciones del Estado).
    # 2. Registro de cuidados comunitarios de SEDESOL: organizaciones de la sociedad civil.
    # 3. Resto (programa de discapacidad de SEDESOL y Google): organización de la sociedad civil si
    #    el nombre indica una forma asociativa (asociación, fundación, federación...).
    # 4. Google sin esas palabras: privada (supuesto). Lo demás queda sin información.
    _o = _df("oferta")
    _pt = shapely.get_geometry(_geom("oferta"), 0)   # cada centro se guarda como multipunto
    oferta = pd.DataFrame({"pob": _o["pob"], "municipio": _o["municipio"].map(_MUN),
                           "nombre": _o["nombre"].fillna(""), "fuente": _o["fuente"],
                           "tipo": _o["tipo"].fillna(""), "gestion": _o["gestion"],
                           "lng": shapely.get_x(_pt), "lat": shapely.get_y(_pt)})
    oferta["fuente_txt"] = oferta["fuente"].map(NOMBRE_FUENTE).fillna(oferta["fuente"])
    # fuente original del registro, para colorear los centros (sin agrupar)
    oferta["grupo"] = oferta["fuente_txt"]
    # colonia o barrio donde está cada centro (vacío si está fuera de las colonias delimitadas)
    oferta["colonia"] = _colonia(shapely.points(oferta["lng"].to_numpy(), oferta["lat"].to_numpy()))
    # municipios sin ningún centro registrado para una población (en Sensenti, personas
    # adultas mayores y personas con discapacidad): su tiempo de viaje no es interpretable
    sin_oferta = {(p, m) for p in unidades for m in ("DC", "Sensenti")
                  if not ((oferta["pob"] == p) & (oferta["municipio"] == m)).any()}
    return (
        colonias,
        geom_colonias,
        oferta,
        sin_oferta,
        tablas_unidades,
        unidades,
    )


@app.cell
def _(BANDAS, UMBRAL_MIN, np, sin_oferta, unidades):
    # ---------------- CIFRAS ----------------
    def banda(df, p):
        """Tramo de tiempo a pie al centro más cercano. Las capas truncan los tiempos muy
        largos (299 o 359 minutos), que quedan en «Más de 60 minutos»."""
        m = df["minutos"].to_numpy()
        b = np.select([m <= 10, m <= UMBRAL_MIN, m <= 30, m <= 60], list(BANDAS)[:4], default=list(BANDAS)[4])
        sin = df["municipio"].map(lambda x: (p, x) in sin_oferta).to_numpy()
        return np.where(sin, list(BANDAS)[5], b)

    for _p, _df in unidades.items():
        _df["banda"] = banda(_df, _p)

    def cifras(p, mun):
        d = unidades[p][unidades[p]["municipio"] == mun]
        tot = d["personas"].sum()
        cerca = d.loc[d["banda"].isin(list(BANDAS)[:2]), "personas"].sum()
        # «lejos»: a más de 20 minutos a pie (o sin centros en el municipio), con demanda alta o baja.
        # Incluye toda la población en desiertos de cuidado: un segmento de discapacidad marcado como
        # desierto figura con 20,0 minutos redondeados y se cuenta también como lejos.
        lejos = d.loc[~d["banda"].isin(list(BANDAS)[:2]) | d["desierto"], "personas"].sum()
        return {"personas": tot, "cerca": cerca, "lejos": lejos,
                "desierto": d.loc[d["desierto"], "personas"].sum(),
                "unidades_desierto": int(d["desierto"].sum()), "sin_oferta": (p, mun) in sin_oferta}

    CIFRAS = {(p, m): cifras(p, m) for p in unidades for m in ("DC", "Sensenti")}
    return (CIFRAS,)


@app.cell
def _(mo):
    # La portada no depende de los datos, para que se vea mientras cargan las capas. Su cifra
    # (36,5 % y 33 % en las tablas 7 y 8 del informe) se recalcula más abajo con las capas de GeoHub.
    mo.Html("""
    <div class="portada">
      <div class="cuerpo">
        <div class="logo"><img alt="Programa de las Naciones Unidas para el Desarrollo (PNUD)"
          src="https://cdn.jsdelivr.net/npm/@undp/design-system-assets@2.0.4/images/pnud-logo-white.svg"></div>
        <div class="texto">
          <h1>Mapa de cuidados de Distrito Central y Sensenti, Honduras</h1>
          <p>Resultados del primer piloto de la Herramienta de Georreferenciación de
          Cuidados en Honduras, implementado en coordinación con la Secretaría de Desarrollo Social (SEDESOL).</p>
        </div>
        <div class="dato">
          <div class="cifra">1 de 3</div>
          <div class="cifra-txt">personas adultas mayores y personas con discapacidad del Distrito Central residen en un
          desierto de cuidado: una zona de alta demanda sin un centro a 20 minutos a pie</div>
        </div>
      </div>
      <div class="pie">PNUD LAC · PNUD Honduras · Herramienta de Georreferenciación de Cuidados (HGC)</div>
    </div>
    """)


@app.cell
def _(mo, seccion):
    # ---------------- POR QUÉ MAPEAR LOS CUIDADOS ----------------
    mo.vstack([
        seccion("Por qué mapear los cuidados"),
        mo.md("""
        Todas las personas necesitan cuidados y apoyo en algún momento de la vida, y algunas los
        necesitan durante toda su vida ([Naciones Unidas, 2024](https://oig.cepal.org/es/documento/transformar-sistemas-cuidados-contexto-objetivos-desarrollo-sostenible-nuestra-agenda)). En Honduras, como en gran parte de
        América Latina y el Caribe, esos cuidados recaen principalmente en las familias y, dentro
        de ellas, en las mujeres. De acuerdo con los últimos datos de uso del tiempo disponibles a nivel nacional, las mujeres hondureñas dedican el
        17,3 % de su tiempo al trabajo doméstico y de cuidados no remunerado, frente al 4,3 % de
        los hombres ([CEPAL, 2025](https://oig.cepal.org/sites/default/files/2025-08/2500386s_web.pdf)). Esta carga limita su participación laboral, económica y social.

        Los servicios de cuidado alivian esa carga solo si las personas pueden llegar a ellos. Que
        un municipio cuente con centros no garantiza el acceso: el costo, la calidad percibida, la distancia, 
        el tiempo de traslado y la forma en que los servicios se distribuyen en el territorio pesan sobre todo
        en los hogares de menores ingresos. En los servicios de cuidado infantil, por ejemplo, la cercanía del
        centro es [uno de los factores que más influyen](https://journals.sagepub.com/doi/10.1177/2158244016652668) en que las familias los usen. 
        Para planificar la política de cuidados hace falta, por lo tanto,
        saber dónde están los servicios, dónde vive la población que puede necesitarlos y qué
        zonas quedan lejos de cualquier centro.

        Con ese fin, el PNUD desarrolló la [Herramienta de Georreferenciación de Cuidados](https://www.undp.org/es/latin-america/publicaciones/cartografias-del-cuidado-en-america-latina-y-el-caribe-herramientas-digitales-para-disenar-politicas-de-cuidado-basadas), hoy en aplicación en
        más de una docena de países. En Honduras se implementó un primer piloto durante 2024-2025,
        en coordinación con la Secretaría de Desarrollo Social (SEDESOL). Esta aplicación se desarrolló en dos 
        territorios con realidades distintas: el **Distrito Central** (Francisco Morazán), de carácter urbano, y **Sensenti**
        (Ocotepeque), de carácter rural. Los resultados [se presentaron en mayo de 2025](https://www.undp.org/es/honduras/noticias/presentan-herramienta-de-georreferenciacion-de-cuidados) y abarcan
        tres poblaciones: niñas y niños de 0 a 5 años, personas adultas mayores y personas con
        discapacidad.

        La oferta mapeada incluye centros públicos, privados y comunitarios que atienden a esas
        poblaciones: centros de cuidado infantil y del sistema educativo que reciben a niñas y
        niños menores de 5 años, centros de día y otros servicios para personas adultas mayores
        y para personas con discapacidad.
        """),
    ], gap=1.0)


@app.cell
def _(POB, mo):
    # botones visibles (no un menú desplegable): esta elección afecta a todo el análisis
    sel_pob = mo.ui.radio(options={v["nombre"]: k for k, v in POB.items()},
                          value=POB["mayores"]["nombre"], inline=True)
    return (sel_pob,)


@app.cell
def _(sel_pob):
    # población seleccionada (el control está en la barra del mapa)
    pob = sel_pob.value
    return (pob,)


@app.cell
def _(mo):
    VISTAS = {
        "Desiertos de cuidado": "desierto",
        "Tiempo a pie al centro más cercano": "tiempo",
        "Población que puede requerir cuidados": "personas",
    }
    sel_vista = mo.ui.dropdown(options=VISTAS, value="Desiertos de cuidado", label="Mapa")
    sel_mun = mo.ui.radio(options={"Distrito Central": "DC", "Sensenti": "Sensenti"}, value="Distrito Central",
                          label="Ir a", inline=True)
    chk_unidades = mo.ui.checkbox(value=True, label="Población")
    chk_centros = mo.ui.checkbox(value=True, label="Centros de cuidado")
    chk_colonias = mo.ui.checkbox(value=False, label="Límites de colonias")
    # mapa base: calles (Carto Voyager, vectorial), topográfico o satelital (teselas de Esri)
    sel_base = mo.ui.dropdown(options={"Calles": "calles", "Topográfico": "World_Topo_Map",
                                       "Imagen satelital": "World_Imagery"}, value="Calles", label="Mapa base")
    sl_opac = mo.ui.slider(start=0.2, stop=1.0, step=0.1, value=0.75, label="Opacidad")
    sel_color = mo.ui.dropdown(options={"Tipo de gestión": "gestion", "Fuente del registro": "grupo"},
                               value="Tipo de gestión", label="Color de los centros")
    return (
        chk_centros,
        chk_colonias,
        chk_unidades,
        sel_base,
        sel_color,
        sel_mun,
        sel_vista,
        sl_opac,
    )


@app.cell
def _(mo):
    # búsqueda activa: ("texto", consulta) desde el buscador o ("colonia", nombre, municipio) desde
    # la tabla de colonias. La última que se usa es la que se muestra en el mapa.
    get_busqueda, set_busqueda = mo.state(None)
    return get_busqueda, set_busqueda


@app.cell
def _(mo, set_busqueda):
    buscador = mo.ui.text(placeholder="Nombre de una colonia o de un centro", label="Buscar",
                          on_change=lambda q: set_busqueda(("texto", q.strip()) if len(q.strip()) >= 3 else None),
                          full_width=True).style({"width": "360px"})
    return (buscador,)


@app.cell
def _(pd):
    # Reglas de búsqueda por nombre, compartidas por el buscador del mapa y el de la tabla de
    # colonias. Se comparan palabras, sin distinguir mayúsculas ni tildes, y con las abreviaturas
    # de la capa de colonias desarrolladas (COL., BO., RES., URB., No.). Las palabras que solo
    # indican el tipo de lugar («colonia», «barrio»...) y los artículos no se exigen: «colonia
    # bella vista» encuentra «BO. BELLA VISTA».
    _ABREV = {r"\bcol\b\.?": "colonia ", r"\bbo\b\.?": "barrio ", r"\bres\b\.?": "residencial ",
              r"\burb\b\.?": "urbanizacion ", r"\bno\.": "numero "}
    _GENERICAS = {"colonia", "barrio", "residencial", "urbanizacion", "aldea", "caserio", "numero",
                  "de", "del", "la", "las", "el", "los", "y"}

    def _norm(textos):
        t = (pd.Series(list(textos), dtype=str).str.normalize("NFKD").str.encode("ascii", "ignore")
             .str.decode("ascii").str.lower())
        for a, b in _ABREV.items():
            t = t.str.replace(a, b, regex=True)
        return t.str.replace(r"[^a-z0-9]+", " ", regex=True).str.strip().to_numpy()

    def coincide(nombres, consulta):
        """Lista de verdadero/falso: qué nombres contienen todas las palabras de la consulta."""
        todas = _norm([consulta])[0].split()
        palabras = [w for w in todas if w not in _GENERICAS] or todas
        return [all(w in n.split() or any(x.startswith(w) for x in n.split()) for w in palabras)
                for n in _norm(nombres)]

    return (coincide,)


@app.cell
def _(coincide, colonias, get_busqueda, oferta, pob):
    # colonias y centros que coinciden con la búsqueda del mapa (reglas en la celda anterior)
    _b = get_busqueda()
    _ix, _cen = [], []
    if _b and _b[0] == "colonia":
        _ix = list(colonias.index[(colonias["colonia"] == _b[1]) & (colonias["municipio"] == _b[2])])
    elif _b:
        _ix = list(colonias.index[coincide(colonias["colonia"], _b[1])])
        _o = oferta[oferta["pob"] == pob]
        _o = _o[coincide(_o["nombre"], _b[1])]
        _cen = list(zip(_o["lat"], _o["lng"]))
    busqueda = {"tipo": _b[0] if _b else None, "consulta": _b[1] if _b else "", "colonias": _ix,
                "centros": set(_cen), "n_centros": len(_cen)}
    return (busqueda,)


@app.cell
def _(
    POB,
    barra,
    buscador,
    chk_centros,
    chk_colonias,
    chk_unidades,
    mo,
    pob,
    seccion,
    sel_base,
    sel_color,
    sel_mun,
    sel_pob,
    sel_vista,
    sl_opac,
):
    _titular = {
        "desierto": f"En rojo, las zonas con alta demanda de cuidados de {POB[pob]['corto']} y sin un centro a 20 "
                    f"minutos a pie.",
        "tiempo": "Cuánto se tarda a pie hasta el centro más cercano: en verde, 20 minutos o menos; en naranja y "
                  "marrón, más.",
        "personas": f"Dónde viven las {POB[pob]['corto']}: cuanto más oscuro, más personas.",
    }[sel_vista.value]
    mo.vstack([
        seccion("El mapa de cuidados en los territorios piloto"),
        mo.vstack([
            mo.Html("<div id='selector-poblacion' style='font-family:var(--sans);font-weight:700;font-size:1.25rem;"
                    "color:var(--tinta)'>Elija la población que quiere analizar</div>"),
            # el control de marimo tiene texto pequeño y no admite estilos internos: se agranda con zoom
            sel_pob.style({"zoom": "1.4"}),
            mo.Html("<div class='nota' style='color:var(--tinta)'>La población elegida se aplica a <b>todo el "
                    "análisis de esta página</b>: el mapa, las cifras, los gráficos de tiempo a pie y la tabla de "
                    "colonias. Para ver otra población, vuelva a este selector. La comparación entre las tres "
                    "poblaciones aparece más abajo, en «Síntesis: hallazgos y necesidades».</div>"),
        ], gap=0.6).style({"background": "rgba(216,59,135,.08)", "border": "2px solid #D83B87",
                           "border-radius": "6px", "padding": "18px 22px"}),
        barra(sel_vista, sel_mun),
        mo.Html(f"<div style='font-family:var(--sans);font-weight:600;font-size:1.4rem;line-height:1.35;color:var(--tinta);"
                f"margin:6px 0 2px'>{_titular}</div>"),
        barra(chk_unidades, chk_centros, sel_color, chk_colonias, sel_base, sl_opac, buscador),
    ], gap=0.6)


@app.cell
def _(CartoStyle, Map, MaplibreBasemap, anywidget, mo):

    ENCUADRE = {"DC": {"longitude": -87.22, "latitude": 14.08, "zoom": 10.2},
                "Sensenti": {"longitude": -88.925, "latitude": 14.525, "zoom": 11.0}}
    mapa = Map(
        layers=[],
        basemap=MaplibreBasemap(style=CartoStyle.Voyager),  
        view_state=ENCUADRE["DC"],
        show_tooltip=True,
        show_side_panel=False,
        height=640,
    )

    mapa._css = str(mapa._css) + ' div:has(> div > button[aria-label="Select BBox"]) { display: none !important; }'

    class _IdsCapas(anywidget.AnyWidget):
        _esm = """
        export default { render({ model }) {
          const proto = Object.getPrototypeOf(model);
          if (Object.getOwnPropertyDescriptor(proto, "model_id")) return;
          let n = 0; const ids = new WeakMap();
          Object.defineProperty(proto, "model_id", { configurable: true, get() {
            if (!ids.has(this)) ids.set(this, "capa-" + (++n));
            return ids.get(this);
          } });
        } };"""

    mo.vstack([mo.ui.anywidget(_IdsCapas()), mapa])
    return ENCUADRE, mapa


@app.cell
def _(ENCUADRE, mapa, sel_mun):
    # lleva el mapa al municipio elegido (en su propia celda: solo se mueve cuando cambia esa opción)
    mapa.fly_to(**ENCUADRE[sel_mun.value], duration=1500)


@app.cell
def _(GESTION, GRUPO_FUENTE, mo, num, oferta, pob, sel_color):
    # Centros de la población elegida (un punto por ubicación: varios centros pueden compartir
    # coordenadas) y leyenda de centros con casillas: al desmarcar un tipo, sus centros se ocultan
    # del mapa. Las casillas vuelven a marcarse al cambiar la población o el color de los centros.
    centros_pob = (oferta[oferta["pob"] == pob].groupby(["lat", "lng"], as_index=False, sort=False)
                   .agg(nombre=("nombre", lambda x: " · ".join(dict.fromkeys(n for n in x if n)) or "Sin nombre"),
                        fuente=("fuente_txt", lambda x: " · ".join(dict.fromkeys(x))), grupo=("grupo", "first"),
                        gestion=("gestion", "first"),
                        tipo=("tipo", lambda x: " · ".join(dict.fromkeys(t for t in x if t)) or "—"),
                        municipio=("municipio", "first")))
    _colores = GESTION if sel_color.value == "gestion" else GRUPO_FUENTE
    _n = centros_pob[sel_color.value].value_counts()
    ley_centros = mo.ui.dictionary({
        g: mo.ui.checkbox(value=True, label=(
            f"<span style='display:inline-block;width:12px;height:12px;border-radius:50%;background:{c};"
            f"border:1px solid #172334;vertical-align:-1px;margin-right:4px'></span>{g} ({num(_n[g])})"))
        for g, c in _colores.items() if g in _n.index})
    return centros_pob, ley_centros


@app.cell
def _(
    BANDAS,
    BitmapTileLayer,
    DESIERTO,
    GESTION,
    GRIS,
    GRUPO_FUENTE,
    MUNICIPIOS,
    POB,
    PolygonLayer,
    RAMPA,
    ScatterplotLayer,
    busqueda,
    centros_pob,
    chk_centros,
    chk_colonias,
    chk_unidades,
    colonias,
    geom_colonias,
    json,
    ley_centros,
    mapa,
    mo,
    np,
    num,
    pa,
    pob,
    rgba,
    sel_base,
    sel_color,
    sel_vista,
    shapely,
    sl_opac,
    tablas_unidades,
    unidades,
):
    # ---------------- CAPAS DEL MAPA ----------------
    vista = sel_vista.value
    uni = unidades[pob]
    _op = sl_opac.value
    _a_col, _a_gris = int(255 * _op), int(120 * _op)
    _geo_campo = pa.field("geometry", pa.binary(), metadata={
        b"ARROW:extension:name": b"geoarrow.wkb",
        b"ARROW:extension:metadata": json.dumps({"crs": "EPSG:4326"}).encode()})

    def _tabla(info, geometria):
        """Tabla para el mapa: columnas de texto (el globo de información) y la geometría."""
        cols = [pa.array([str(x) for x in v], type=pa.string()) for v in info.values()]
        return pa.table(cols + [pa.array(geometria, type=pa.binary())],
                        schema=pa.schema([pa.field(k, pa.string()) for k in info] + [_geo_campo]))

    # relleno de las unidades según la vista
    _cortes = np.array([])
    if vista == "personas":
        _v = uni["personas"].to_numpy()
        _cortes = np.unique(np.quantile(_v, [0.2, 0.4, 0.6, 0.8]).round(0))
        _cortes = _cortes[_cortes >= 1]
        _rampa = RAMPA[-(len(_cortes) + 1):]
        _fill = np.array([rgba(_rampa[c], _a_col) for c in np.searchsorted(_cortes, _v, side="right")], dtype=np.uint8)
    elif vista == "tiempo":
        _fill = np.array([rgba(BANDAS[b], _a_col) for b in uni["banda"]], dtype=np.uint8)
    else:
        _fill = np.array([rgba(DESIERTO, _a_col) if d else rgba(GRIS, _a_gris) for d in uni["desierto"]], dtype=np.uint8)

    _minutos = np.where(uni["banda"] == list(BANDAS)[5], "sin centros identificados en el municipio",
                        np.where(uni["minutos"] > 60, "más de 60", uni["minutos"].round(0).astype("int64").astype(str)))
    _info = {
        "Unidad": ["Segmento censal (Censo 2013)" if pob == "discapacidad" else "Hexágono de unas 10 ha"] * len(uni),
        "Municipio": uni["municipio"].map(MUNICIPIOS),
        "Colonia": uni["colonia"].replace("", "fuera de las colonias delimitadas"),
        POB[pob]["nombre"]: uni["personas"].round(0).astype("int64"),
        "Minutos a pie al centro más cercano": _minutos,
        "Centro más cercano": np.where((uni["banda"] == list(BANDAS)[5]) | (uni["centro"] == ""), "—", uni["centro"]),
        "Desierto de cuidado": np.where(uni["desierto"], "Sí", "No"),
    }
    _tablas, _rellenos, _bordes, _anchos = [], [], [], []
    if chk_unidades.value:
        _tablas.append(_tabla(_info, tablas_unidades[pob]["geometry"].to_pylist()))
        _rellenos.append(_fill)
        _bordes.append(np.tile(np.array([255, 255, 255, int(150 * _op)], dtype=np.uint8), (len(uni), 1)))
        _anchos.append(np.full(len(uni), 0.4, dtype=np.float32))
    if chk_colonias.value:
        # solo el contorno, encima de las unidades (todo va en UNA capa de polígonos: dentro de
        # marimo, lonboard dibuja una sola capa por tipo)
        _n = len(colonias)
        _tablas.append(_tabla({k: (colonias["colonia"] if k == "Colonia" else
                                   colonias["municipio"].map(MUNICIPIOS) if k == "Municipio" else
                                   ["Colonia o barrio"] * _n if k == "Unidad" else ["—"] * _n) for k in _info},
                              shapely.to_wkb(geom_colonias)))
        _rellenos.append(np.zeros((_n, 4), dtype=np.uint8))
        _bordes.append(np.tile(np.array(rgba("#172334", 200), dtype=np.uint8), (_n, 1)))
        _anchos.append(np.full(_n, 0.8, dtype=np.float32))
    # colonias encontradas con el buscador o elegidas en la tabla: contorno oscuro grueso
    _ix = busqueda["colonias"]
    if _ix:
        _k = len(_ix)
        _tablas.append(_tabla({k: (list(colonias["colonia"].iloc[_ix]) if k == "Colonia" else
                                   list(colonias["municipio"].iloc[_ix].map(MUNICIPIOS)) if k == "Municipio" else
                                   ["Colonia encontrada"] * _k if k == "Unidad" else ["—"] * _k) for k in _info},
                              list(shapely.to_wkb(geom_colonias[_ix]))))
        _rellenos.append(np.tile(np.array(rgba("#172334", 25), dtype=np.uint8), (_k, 1)))
        _bordes.append(np.tile(np.array(rgba("#172334"), dtype=np.uint8), (_k, 1)))
        _anchos.append(np.full(_k, 4.0, dtype=np.float32))
    _capas = []
    if sel_base.value != "calles":
        _capas.append(BitmapTileLayer(
            data=f"https://server.arcgisonline.com/ArcGIS/rest/services/{sel_base.value}/MapServer/tile/{{z}}/{{y}}/{{x}}",
            tile_size=256, max_zoom=19, min_zoom=0))
    if _tablas:
        _capas.append(PolygonLayer(table=pa.concat_tables(_tablas).combine_chunks(), get_fill_color=np.concatenate(_rellenos),
                                   get_line_color=np.concatenate(_bordes), get_line_width=np.concatenate(_anchos),
                                   line_width_units="pixels", pickable=True, auto_highlight=True))
    _colores = GESTION if sel_color.value == "gestion" else GRUPO_FUENTE
    _claros = {"#FFC20E", "#C9CED6", "#F28CB1", "#6CC5EA"}   # colores claros: borde oscuro; los oscuros llevan borde blanco
    # centros de los tipos marcados en la leyenda
    _visibles = [g for g, v in ley_centros.value.items() if v]
    _c = centros_pob[centros_pob[sel_color.value].isin(_visibles)].reset_index(drop=True)
    # centros encontrados con el buscador: más grandes y con borde celeste
    _hit = np.array([(a, b) in busqueda["centros"] for a, b in zip(_c["lat"], _c["lng"])], dtype=bool)
    if chk_centros.value and len(_c):
        _capas.append(ScatterplotLayer(
            table=_tabla({"Centro": _c["nombre"], "Gestión": _c["gestion"], "Fuente": _c["fuente"], "Tipo": _c["tipo"],
                          "Municipio": _c["municipio"].map(MUNICIPIOS)},
                         shapely.to_wkb(shapely.points(_c["lng"].to_numpy(), _c["lat"].to_numpy()))),
            get_fill_color=np.array([rgba(_colores[g]) for g in _c[sel_color.value]], dtype=np.uint8),
            get_line_color=np.array([rgba("#00A8E8" if h else "#172334" if _colores[g] in _claros else "#FFFFFF")
                                     for g, h in zip(_c[sel_color.value], _hit)], dtype=np.uint8),
            stroked=True, get_line_width=np.where(_hit, 3.5, 1.4).astype(np.float32), line_width_units="pixels",
            radius_units="pixels", get_radius=np.where(_hit, 10, 5).astype(np.float32), radius_min_pixels=3,
            pickable=True, auto_highlight=True))
    mapa.layers = _capas

    # ---------------- LEYENDA ----------------
    def _fila(color, texto, redondo=False, borde="#888"):
        return (f"<div style='display:flex;align-items:center;gap:7px'>"
                f"<span style='flex:none;width:14px;height:14px;background:{color};border:1px solid {borde};"
                f"border-radius:{'50%' if redondo else '3px'}'></span><span>{texto}</span></div>")

    _salto = "<div style='flex-basis:100%;height:2px'></div>"
    _ley = ""
    if chk_unidades.value and vista == "desierto":
        _ley = _fila(DESIERTO, "Desierto de cuidado") + _fila(GRIS, "Fuera de desierto de cuidado")
    elif chk_unidades.value and vista == "tiempo":
        _ley = "".join(_fila(c, b) for b, c in BANDAS.items() if b in set(uni["banda"]))
    elif chk_unidades.value:
        _k = [int(x) for x in _cortes]
        _etq = ([f"Menos de {_k[0]}"] + [f"{a} a {b - 1}" if b - 1 > a else f"{a}" for a, b in zip(_k[:-1], _k[1:])]
                + [f"{_k[-1]} o más"]) if _k else ["1 o más"]
        _ley = "".join(_fila(c, t) for c, t in zip(_rampa, _etq))
    if chk_colonias.value:
        _ley += _salto + _fila("transparent", "Límite de colonia o barrio", borde="#172334")
    if busqueda["tipo"] == "texto":
        _nc = colonias["colonia"].iloc[_ix].nunique()
        _ley += _salto + (f"<span>Búsqueda «{busqueda['consulta']}»: {_nc} {'colonia' if _nc == 1 else 'colonias'} y "
                          f"{busqueda['n_centros']} {'centro' if busqueda['n_centros'] == 1 else 'centros'} que atienden "
                          f"a {POB[pob]['corto']}</span>")
    _nombres = set(zip(colonias["colonia"].iloc[_ix], colonias["municipio"].iloc[_ix]))
    if len(_nombres) == 1:
        _nom, _mun = next(iter(_nombres))
        _u = uni[(uni["colonia"] == _nom) & (uni["municipio"] == _mun)]
        _ley += _salto + _fila("transparent", f"<b>{_nom}</b>: aproximadamente {num(_u['personas'].sum())} {POB[pob]['corto']}, de "
                               f"las cuales aproximadamente {num(_u.loc[_u['desierto'], 'personas'].sum())} residen en desiertos de "
                               f"cuidado", borde="#172334;border-width:3px")
    elif _nombres:
        _ley += _fila("transparent", "Colonias encontradas", borde="#172334;border-width:3px")
    if busqueda["n_centros"] and chk_centros.value:
        _ley += _fila("transparent", "Centros encontrados", True, "#00A8E8;border-width:3px")
    if sel_base.value != "calles":
        _ley += _salto + ("<span>Mapa base: Esri, Maxar, Earthstar Geographics</span>" if sel_base.value == "World_Imagery"
                          else "<span>Mapa base: Esri, HERE, Garmin, OpenStreetMap y comunidad de usuarios de SIG</span>")
    _titulo = {"desierto": "Desiertos de cuidado", "tiempo": "Tiempo a pie al centro más cercano",
               "personas": f"{POB[pob]['corto'].capitalize()} por unidad territorial"}[vista]
    _ley_c = mo.hstack(
        [mo.Html("<span class='nota' style='font-size:.95rem;font-weight:600'>Centros, según "
                 + ("tipo de gestión" if sel_color.value == "gestion" else "fuente del registro")
                 + ":</span>")]
        + [ley_centros[g] for g in ley_centros.value], justify="start", gap=1.2, wrap=True)
    mo.vstack([
        mo.Html(f"<div class='nota' style='font-size:.95rem'><div style='font-weight:700;margin-bottom:6px'>{_titulo}</div>"
                f"<div style='display:flex;flex-wrap:wrap;column-gap:18px;row-gap:4px'>{_ley}</div></div>"),
        *([_ley_c] if chk_centros.value and len(ley_centros.value) else []),
        mo.md(
        f"<span class='nota' style='font-size:.9rem'>"
        + ("Cada unidad es un segmento censal del Censo 2013; en las zonas rurales son muy extensos. "
           if pob == "discapacidad" else "Cada unidad es un hexágono de unas 10 hectáreas. ")
        + f"Se muestran las {num(len(uni))} unidades con población estimada. Los puntos son los centros "
          "identificados que atienden a esta población; puede haber iniciativas comunitarias sin registro que no "
          "figuran en el mapa. Entre paréntesis, cuántas ubicaciones hay de cada tipo; desmarque un tipo para ocultarlo. Pase el cursor sobre una unidad o un centro "
          "para consultar sus datos.</span>"),
    ], gap=0.5)


@app.cell
def _(
    CIFRAS,
    MUNICIPIOS,
    POB,
    VOLVER,
    hallazgo,
    mo,
    nota,
    num,
    pct,
    pob,
    seccion,
    tarjetas,
):
    # ---------------- DESIERTOS DE CUIDADO ----------------
    _c = {m: CIFRAS[(pob, m)] for m in ("DC", "Sensenti")}

    def _tarjetas(m):
        c = _c[m]
        lejos = ((f"Todas: aproximadamente {num(c['personas'])} {POB[pob]['corto']}" if c["sin_oferta"] else
                  f"Aproximadamente {num(c['lejos'])} de {num(c['personas'])} {POB[pob]['corto']}")
                 + (". No se identificaron centros para esta población en el municipio" if c["sin_oferta"] else ""))
        return [(f"A más de 20 minutos a pie de un centro, {MUNICIPIOS[m]}", pct(c["lejos"], c["personas"]),
                 lejos, "#E87722"),
                (f"En desiertos de cuidado, {MUNICIPIOS[m]}", pct(c["desierto"], c["personas"]),
                 f"Aproximadamente {num(c['desierto'])} de {num(c['personas'])} {POB[pob]['corto']}", "#C62828")]

    _sn = CIFRAS[("ninez", "Sensenti")]
    _lectura = {
        "ninez": "La gran mayoría de las niñas y niños de 0 a 5 años vive cerca de algún centro, gracias a la "
                 "extensa red de centros de educación prebásica. Aun así, la cifra en desiertos de cuidado es "
                 "relevante por la importancia de la atención temprana para el desarrollo infantil. En Sensenti, "
                 f"casi 1 de cada 5 niñas y niños vive a más de 20 minutos a pie de un centro "
                 f"({pct(_sn['lejos'], _sn['personas'])}), pero se trata de población dispersa en zonas rurales "
                 f"de baja densidad, por lo que solo el {pct(_sn['desierto'], _sn['personas'])} reside en "
                 "desiertos de cuidado.",
        "mayores": "Las personas adultas mayores enfrentan una brecha mucho mayor que la primera infancia. La "
                   "distancia es una barrera significativa para una población que con frecuencia tiene "
                   "restricciones para desplazarse, y puede derivar en aislamiento o en una mayor carga de "
                   "cuidados no remunerados para las familias.",
        "discapacidad": "La población con alguna discapacidad presenta la situación más crítica en Sensenti, donde "
                        "no se identificaron centros que la atiendan. En el Distrito Central, una de cada tres "
                        "personas con alguna discapacidad reside en un desierto de cuidado.",
    }[pob]
    # fuente de los conteos de población de las tarjetas
    _fuente = ("Fuente de la población: Censo de Población y Vivienda 2013 (INE), por segmento censal. Las "
               "cifras corresponden a 2013 y no se actualizaron a la población actual."
               if pob == "discapacidad" else
               "Fuente de la población: estimaciones de alta resolución de OCHA y Meta para 2019 "
               "(<a href='https://data.humdata.org/dataset/honduras-high-resolution-population-density-maps-demographic-estimates' target='_blank'>HDX</a>), que distribuyen la población del censo con "
               "proyecciones e imágenes satelitales. Son estimaciones modeladas y pueden diferir de la "
               "población real de cada zona, por lo que las cifras deben leerse como aproximaciones.")
    _ajuste = ("Para esta población, la cifra de personas a más de 20 minutos usa ese umbral en todos los "
               "segmentos, sin el ajuste por superficie que se aplica para identificar los desiertos. "
               if pob == "discapacidad" else "")
    _sin = ("En Sensenti no se identificaron centros para esta población en los registros administrativos ni en "
            "las fuentes en línea consultadas. Esto no descarta que existan iniciativas comunitarias sin registro, "
            "que solo un trabajo de campo permitiría identificar. Con la información disponible, toda zona con alta "
            "demanda del municipio se clasifica como desierto de cuidado. " if _c["Sensenti"]["sin_oferta"] else "")
    mo.vstack([
        seccion("Población que reside en desiertos de cuidado", f"{POB[pob]['nombre']}. {VOLVER}"),
        mo.Html("""
        <div class="concepto">
          <div class="ecuacion">
            <div class="termino">Alta demanda potencial de cuidados</div>
            <div class="op">+</div>
            <div class="termino">Más de 20 minutos a pie hasta el centro de cuidado más cercano</div>
            <div class="op">=</div>
            <div class="termino resultado">Desierto de cuidado</div>
          </div>

          <p class="def">
            Los **desiertos de cuidado** son zonas donde **se concentra población que necesita cuidados**,
            pero **no hay servicios de cuidado a los que pueda llegar en un tiempo razonable**,
            caminando o en transporte público. En un desierto de cuidado las personas siguen recibiendo cuidados, pero estos recaen
            casi por completo en sus familias, y en particular en las mujeres, que los asumen sin
            remuneración y muchas veces sin reconocimiento. (<a href="https://www.undp.org/es/latin-america/publicaciones/cartografias-del-cuidado-en-america-latina-y-el-caribe-herramientas-digitales-para-disenar-politicas-de-cuidado-basadas" target="_blank">PNUD, 2025</a>).
          </p>

          <p class="def">
            En este análisis, una zona (un hexágono o un
            segmento censal) es desierto de cuidado cuando cumple las dos condiciones. Su demanda
            es igual o mayor que la mediana del municipio, y el centro más cercano que atiende a esa
            población está a más de 20 minutos a pie. En los segmentos rurales más extensos, ese
            tiempo se ajusta según la superficie y la densidad del segmento mediante un factor de corrección dinámico.
          </p>

          <p class="def">
            Ubicar estas zonas permite decidir dónde ampliar la oferta, dónde fortalecer las
            iniciativas comunitarias y dónde mejorar el acceso a los centros que ya existen.
          </p>
        </div>
        """),
        mo.md("""
        Para cada municipio se presentan dos cifras. La primera cuenta a todas las personas que viven
        a más de 20 minutos a pie del centro más cercano, en zonas de demanda alta o baja. La segunda
        cuenta solo a las que, dentro de ese grupo, residen en desiertos de cuidado. La diferencia
        corresponde a personas que viven lejos de un centro en zonas con menos población de su
        grupo, donde un nuevo servicio llegaría a menos personas.
        """),
        tarjetas(_tarjetas("DC") + _tarjetas("Sensenti")),
        # en cursiva y más pequeña, para que se lea como fuente y no como parte del texto
        mo.Html(f"<div class='nota' style='font-style:italic;font-size:.88rem;margin-top:-4px'>{_fuente}</div>"),
        hallazgo(f"En el Distrito Central, aproximadamente {num(_c['DC']['lejos'])} {POB[pob]['corto']} viven a "
                 f"más de 20 minutos a pie de un centro, y aproximadamente {num(_c['DC']['desierto'])} "
                 f"({pct(_c['DC']['desierto'], _c['DC']['lejos'])} de ese grupo) residen en desiertos de "
                 f"cuidado. " + _lectura),
        nota(_sin + _ajuste + "Los porcentajes se expresan sobre el total de la población seleccionada en "
             "cada municipio."
             + (" El análisis actual no distingue entre edades de niños y niñas atendidas; sin embargo, la "
                "mayoría de la oferta disponible es dirigida a niños y niñas entre 3 y 5 años."
                if pob == "ninez" else "")),
    ], gap=1.1)


@app.cell
def _(
    BANDAS,
    CIFRAS,
    EN,
    MUNICIPIOS,
    POB,
    VOLVER,
    alt,
    hallazgo,
    mo,
    nota,
    pct,
    pob,
    seccion,
    unidades,
):
    # ---------------- TIEMPO DE VIAJE ----------------
    _d = (unidades[pob].groupby(["municipio", "banda"])["personas"].sum().reset_index())
    _d["Municipio"] = _d["municipio"].map(MUNICIPIOS)
    _d["Total"] = _d.groupby("municipio")["personas"].transform("sum")
    _d["Porcentaje"] = 100 * _d["personas"] / _d["Total"]
    _d["orden"] = _d["banda"].map({b: i for i, b in enumerate(BANDAS)})
    _presentes = [b for b in BANDAS if b in set(_d["banda"])]
    _graf = alt.Chart(_d, title=alt.Title(f"Tiempo a pie hasta el centro más cercano, en % de las {POB[pob]['corto']}",
                                          anchor="start", fontSize=18, fontWeight=600, color="#172334")).mark_bar(
        height=30).encode(
        y=alt.Y("Municipio:N", sort=list(MUNICIPIOS.values()), title=None,
                axis=alt.Axis(ticks=False, domain=False, labelFontSize=17, labelPadding=10, labelColor="#172334")),
        x=alt.X("Porcentaje:Q", stack="normalize", title=None, axis=alt.Axis(format="%", grid=False, labelFontSize=15, values=[0, 0.25, 0.5, 0.75, 1])),
        color=alt.Color("banda:N", title=None, scale=alt.Scale(domain=_presentes, range=[BANDAS[b] for b in _presentes]),
                        legend=alt.Legend(orient="bottom", columns=3, labelFontSize=16, symbolSize=220, columnPadding=28, rowPadding=8, labelOffset=8, labelLimit=360)),
        order=alt.Order("orden:Q"),
        tooltip=[alt.Tooltip("Municipio:N"), alt.Tooltip("banda:N", title="Tiempo"),
                 alt.Tooltip("personas:Q", format=",.0f", title="Personas"),
                 alt.Tooltip("Porcentaje:Q", format=".1f", title="%")],
    ).properties(width="container", height=alt.Step(48)).configure_view(strokeWidth=0).configure(font="'Source Sans 3', sans-serif")

    _txt = []
    for _m in ("DC", "Sensenti"):
        _c = CIFRAS[(pob, _m)]
        if _c["sin_oferta"]:
            _txt.append(f"{EN[_m]} no se identificaron centros para esta población, por lo que nadie "
                        f"tiene un centro identificado al alcance a pie dentro del municipio")
        else:
            _txt.append(f"{EN[_m]}, el {pct(_c['cerca'], _c['personas'])} reside a 20 minutos a pie o "
                        f"menos del centro más cercano")
    mo.vstack([
        seccion("Cuánto se tarda a pie hasta el centro más cercano",
                f"{POB[pob]['nombre']}. {VOLVER} Tiempo de caminata por la red vial desde cada hexágono o segmento censal "
                "hasta el centro más cercano que atiende a esta población."),
        _graf,
        hallazgo(f"Para las {POB[pob]['corto']}, {_txt[0]}; {_txt[1]}."),
        nota("El tiempo se calcula desde el centro geométrico de cada unidad, con el servicio de rutas de "
             "OpenStreetMap, e incorpora la red vial y la pendiente del terreno. Los tiempos muy largos aparecen "
             "truncados en las capas de origen y se agrupan aquí como «más de 60 minutos». El cálculo mide la "
             "distancia al centro más cercano, no la disponibilidad de cupos en ese centro."),
    ], gap=1.1)


@app.cell
def _(mo):
    # buscador de la tabla de colonias: usa las mismas reglas que el buscador del mapa
    buscar_colonia = mo.ui.text(placeholder="Nombre de una colonia o barrio", label="Buscar en la tabla",
                                full_width=True)
    return (buscar_colonia,)


@app.cell
def _(
    POB,
    VOLVER,
    buscar_colonia,
    coincide,
    mo,
    nota,
    num,
    pct,
    pd,
    pob,
    seccion,
    set_busqueda,
    unidades,
):
    # ---------------- COLONIAS ----------------
    _d = unidades[pob]
    _dc = _d[(_d["municipio"] == "DC") & _d["desierto"]]
    _tot = _dc["personas"].sum()
    _en_col = _dc.loc[_dc["colonia"] != "", "personas"].sum()
    # una fila por colonia del Distrito Central con población de este grupo
    _u = _d[(_d["municipio"] == "DC") & (_d["colonia"] != "") & (_d["personas"] > 0)]
    _g = _u.assign(_pm=_u["minutos"] * _u["personas"],
                   _pd=_u["personas"].where(_u["desierto"], 0)).groupby("colonia")[["_pd", "_pm", "personas"]].sum()
    _t = pd.DataFrame({
        "Colonia o barrio": _g.index,
        "Personas en desierto": _g["_pd"].round(0).astype(int).to_numpy(),
        # tiempo a pie al centro más cercano: promedio de todas las unidades de la colonia (sean o no
        # desierto), ponderado por su población
        "Minutos a pie (promedio)": (_g["_pm"] / _g["personas"]).round(0).astype(int).to_numpy(),
    }).sort_values("Personas en desierto", ascending=False, kind="stable").reset_index(drop=True)
    # sin búsqueda, las quince colonias con más población en desiertos; con búsqueda, todas las que
    # coinciden, aunque no tengan población en desiertos (el buscador propio de marimo exige el texto
    # exacto y no encuentra «colonia bella vista»)
    _q = buscar_colonia.value.strip()
    if len(_q) >= 3:
        _vista = _t[coincide(_t["Colonia o barrio"], _q)]
    else:
        _vista = _t[_t["Personas en desierto"] > 0].head(15)
    tabla_colonias = mo.ui.table(_vista, selection="single", pagination=False, show_column_summaries=False,
                                 show_search=False, show_data_types=False,
                                 on_change=lambda v: set_busqueda(("colonia", v.iloc[0, 0], "DC") if v is not None and len(v) else None),
                                 label="Seleccione una fila para ubicar la colonia en el mapa.")
    _aviso = (f"Ninguna colonia o barrio del Distrito Central coincide con «{_q}»."
              if len(_q) >= 3 and not len(_vista) else "")
    mo.vstack([
        seccion("Colonias del Distrito Central con más personas en desiertos de cuidado",
                f"{POB[pob]['nombre']}. {VOLVER} Las quince colonias o barrios con más población en desiertos de cuidado. Con el buscador se puede consultar cualquier otra colonia."),
        buscar_colonia.style({"width": "360px"}),
        *([tabla_colonias] if len(_vista) else []),
        *([nota(_aviso)] if _aviso else []),
        *([] if (_t["Personas en desierto"] > 0).any() else [mo.md("_No hay población en desiertos de cuidado dentro de las colonias delimitadas._")]),
        nota(f"De las aproximadamente {num(_tot)} {POB[pob]['corto']} que residen en desiertos de cuidado en el "
             f"Distrito Central, unas {num(_en_col)} ({pct(_en_col, _tot)}) viven dentro de alguna de las colonias delimitadas. El resto "
             f"reside en zonas periurbanas y rurales del municipio, fuera de la trama de colonias. Cada unidad se "
             f"asigna a la colonia que contiene su punto central"
             + (", lo que en los segmentos censales extensos es una aproximación" if pob == "discapacidad" else "")
             + ". El tiempo a pie es el promedio de todas las unidades de la colonia, sean o no desierto, "
               "ponderado por su población. En Sensenti, la capa de colonias solo delimita "
               "tres barrios del casco urbano."),
    ], gap=0.8)


@app.cell
def _(busqueda, geom_colonias, mapa, np, shapely):
    # acerca el mapa a lo encontrado (colonias y centros); con muchos resultados, se aleja lo necesario
    _g = list(geom_colonias[busqueda["colonias"]]) + [shapely.points(b, a) for a, b in busqueda["centros"]]
    if _g:
        _x0, _y0, _x1, _y1 = shapely.total_bounds(np.array(_g))
        _span = max(_x1 - _x0, (_y1 - _y0) * 1.9, 1e-4)
        mapa.fly_to(longitude=(_x0 + _x1) / 2, latitude=(_y0 + _y1) / 2,
                    zoom=float(np.clip(np.log2(450 / _span), 10, 15)), duration=1500)


@app.cell
def _(GESTION, POB, alt, hallazgo, mo, nota, num, oferta, pct, seccion):
    # ---------------- QUIÉN GESTIONA LOS CENTROS ----------------
    # un gráfico por municipio, con el mismo formato; en Sensenti solo se identificaron centros para
    # la primera infancia
    _ge = oferta.groupby(["municipio", "pob", "gestion"]).size().rename("centros").reset_index()
    _ge["Población"] = _ge["pob"].map(lambda p: POB[p]["nombre"])
    _ge["orden"] = _ge["gestion"].map({g: i for i, g in enumerate(GESTION)})
    _ge["Porcentaje"] = [pct(a, b) for a, b in zip(
        _ge["centros"], _ge.groupby(["municipio", "pob"])["centros"].transform("sum"))]

    def _grafico(mun, titulo):
        d = _ge[_ge["municipio"] == mun]
        return alt.Chart(d, title=alt.Title(titulo, anchor="start", fontSize=18, fontWeight=600,
                                            color="#172334")).mark_bar(height=26).encode(
            y=alt.Y("Población:N", sort=[POB[p]["nombre"] for p in POB], title=None,
                    # minExtent: mismo margen en los dos gráficos, para que las barras queden alineadas
                    axis=alt.Axis(labelLimit=320, minExtent=290, ticks=False, domain=False, labelFontSize=16,
                                  labelPadding=10, labelColor="#172334")),
            x=alt.X("centros:Q", stack="normalize", title=None,
                    axis=alt.Axis(format="%", grid=False, labelFontSize=15, values=[0, 0.25, 0.5, 0.75, 1])),
            color=alt.Color("gestion:N", title=None,
                            scale=alt.Scale(domain=list(GESTION), range=list(GESTION.values())),
                            legend=alt.Legend(orient="bottom", direction="horizontal", columns=2, labelFontSize=16,
                                              symbolSize=220, columnPadding=28, rowPadding=8, labelOffset=8, labelLimit=400,
                                              values=[g for g in GESTION if g in set(d["gestion"])])),
            order=alt.Order("orden:Q"),
            tooltip=[alt.Tooltip("Población:N"), alt.Tooltip("gestion:N", title="Gestión"),
                     alt.Tooltip("centros:Q", title="Centros"), alt.Tooltip("Porcentaje:N", title="% del total")],
        ).properties(width="container", height=alt.Step(40)).configure_view(strokeWidth=0).configure(
            font="'Source Sans 3', sans-serif")

    def _ng(p, g=None, m="DC"):
        s = oferta[(oferta["pob"] == p) & (oferta["municipio"] == m)]
        return len(s) if g is None else int((s["gestion"] == g).sum())

    _osc = "Organización de la sociedad civil"
    mo.vstack([
        seccion("Quién gestiona los centros de cuidado",
                "Tipo de gestión de los centros registrados en el Distrito Central y Sensenti."),
        _grafico("DC", "Centros registrados en Distrito Central, según el tipo de gestión"),
        _grafico("Sensenti", "Centros registrados en Sensenti, según el tipo de gestión"),
        hallazgo(
            f"En Distrito Central, la oferta para personas adultas mayores y para personas con discapacidad "
            f"descansa en organizaciones de la sociedad civil: {_ng('mayores', _osc)} de los {_ng('mayores')} centros "
            f"para personas adultas mayores y {_ng('discapacidad', _osc)} de los {_ng('discapacidad')} para personas "
            f"con discapacidad son asociaciones, fundaciones u ONG. Entre los centros para personas adultas mayores, "
            f"{_ng('mayores', 'Privada')} son privados y solo {_ng('mayores', 'Pública')} figura como público. En la "
            f"primera infancia, en cambio, algo más de la mitad de los centros es pública "
            f"({num(_ng('ninez', 'Pública'))} de {num(_ng('ninez'))}), casi todos de la Secretaría de Educación. "
            f"En Sensenti solo se identificaron centros para la primera infancia, y {_ng('ninez', 'Pública', 'Sensenti')} "
            f"de los {_ng('ninez', None, 'Sensenti')} son públicos."),
        nota("El tipo de gestión se deduce de la fuente, del campo de administración del registro cuando existe y, "
             "en su defecto, del nombre del centro. Se consideran públicos los centros de la Secretaría de Educación "
             "registrados como gubernamentales y los de la Alcaldía del Distrito Central, SENAF y SEMUJER; "
             "organizaciones de la sociedad civil, los del registro de cuidados comunitarios de SEDESOL y los que en "
             "su nombre se identifican como asociación, fundación, federación, comité, patronato u otra forma "
             "asociativa; y privados, los centros educativos no gubernamentales, los del programa de personas "
             "adultas mayores de SEDESOL registrados como privados y los encontrados en Google Places, salvo que su "
             "nombre indique una organización de la sociedad civil. Este último es un supuesto: la búsqueda en línea "
             "no informa quién gestiona el centro. Los centros del programa de discapacidad de SEDESOL cuyo nombre "
             "no permite clasificarlos quedan sin información. Estos conteos pueden contener errores y deben leerse con precaución."),
    ], gap=1.1)


@app.cell
def _(CIFRAS, MUNICIPIOS, POB, mo, nota, num, pct, seccion):
    # ---------------- SÍNTESIS: HALLAZGOS Y NECESIDADES ----------------
    # Cierra los resultados. Una ficha por tema: a la izquierda, las cifras de los dos territorios;
    # a la derecha, las necesidades; abajo, la precaución con que hay que leerlas. Las cifras y las
    # barras se calculan con los datos. HTML y CSS propios (estilos .sintesis).
    _ROJO, _NARANJA, _RESTO = "#C62828", "#E87722", "#E3E7EC"

    def _barra(titulo, partes, total):
        """Barra con etiqueta al pasar el cursor (o al tocarla). partes: (nombre, cantidad, color, texto de la cantidad)."""
        filas = "".join(f"<div><i style='background:{c}'></i><span>{n}</span><strong>{pct(v, total)} ({t})</strong></div>"
                        for n, v, c, t in partes)
        return (f"<div class='grafico' tabindex='0'><div class='barra'>"
                + "".join(f"<span style='width:{100 * v / total:.2f}%;background:{c}'></span>" for _, v, c, _ in partes)
                + f"</div><div class='etiqueta' role='tooltip'><b>{titulo}</b>{filas}</div></div>")

    def _poblacion(pob, mun):
        """Porcentaje en desiertos; la etiqueta de la barra da el desglose completo."""
        c, lugar = CIFRAS[(pob, mun)], MUNICIPIOS[mun]
        tot, des = c["personas"], c["desierto"]
        pie = ("No se identificaron centros para esta población" if c["sin_oferta"]
               else f"Aproximadamente el {pct(c['lejos'], tot)} vive a más de 20 minutos a pie de un centro")
        lejos = ("Sin centros identificados, fuera de un desierto" if c["sin_oferta"]
                 else "A más de 20 minutos, fuera de un desierto")
        partes = [("En desiertos de cuidado", des, _ROJO), (lejos, c["lejos"] - des, _NARANJA)]
        if not c["sin_oferta"]:
            partes.append(("A 20 minutos o menos", tot - c["lejos"], _RESTO))
        return (f"<div class='terr'><div class='fila'><span class='lugar'>{lugar}</span>"
                f"<span class='valor'>{pct(des, tot)} <small>en desiertos</small></span></div>"
                + _barra(f"{lugar}: aproximadamente {num(tot)} {POB[pob]['corto']}",
                         [(n, v, k, f"aprox. {num(v)}") for n, v, k in partes], tot)
                + f"<div class='pie'>{pie}</div></div>")

    def _ficha(titulo, datos, necesidades, cuidado):
        return (f"<div class='ficha'><div class='cuerpo'><div class='datos'><h3>{titulo}</h3>{''.join(datos)}</div>"
                f"<div class='necesidad'><div class='rotulo'>Qué se necesita</div><ul>"
                + "".join(f"<li>{n}</li>" for n in necesidades)
                + f"</ul></div></div><div class='cuidado'><b>A tener en cuenta:</b> {cuidado}</div></div>")

    def _dos(pob):
        return [_poblacion(pob, "DC"), _poblacion(pob, "Sensenti")]

    _filas = "\n".join(
        f"| {POB[p]['nombre']} | {MUNICIPIOS[m]} | {num(c['personas'])} | {num(c['lejos'])} ({pct(c['lejos'], c['personas'])}) "
        f"| {num(c['desierto'])} ({pct(c['desierto'], c['personas'])}) |"
        for p in POB for m in MUNICIPIOS for c in [CIFRAS[(p, m)]])
    mo.vstack([
        seccion("Síntesis: hallazgos y necesidades",
                "Una primera lectura territorial de la oferta y la demanda de cuidados, para orientar dónde "
                "profundizar el diagnóstico y qué zonas priorizar."),
        mo.Html(
            "<div class='sintesis'><div class='leyenda'>"
            f"<span><i style='background:{_ROJO}'></i>Reside en un desierto de cuidado</span>"
            f"<span><i style='background:{_NARANJA}'></i>A más de 20 minutos a pie o sin centros identificados, fuera de un desierto</span>"
            f"<span><i style='background:{_RESTO}'></i>A 20 minutos o menos</span></div>"
            + _ficha(
                "Primera infancia", _dos("ninez"),
                ["Conocer en mayor profundidad la oferta para niñas y niños de 0 a 2 años.",
                 "Relevar cupos, horarios y calidad de los centros.",
                 "En zonas rurales, evaluar modalidades adecuadas a la población dispersa.",
                 "Realizar trabajo de campo para identificar iniciativas comunitarias y caracterizar la oferta disponible."],
                "la mayoría de la oferta se dirige a niñas y niños de 3 a 5 años, y la cercanía de un centro no "
                "garantiza el acceso.")
            + _ficha(
                "Personas adultas mayores", _dos("mayores"),
                ["Ampliar la oferta de cercanía, con prioridad en los desiertos de cuidado.",
                 "Evaluar servicios domiciliarios y de transporte.",
                 "Conocer la capacidad y la sostenibilidad de las organizaciones de la sociedad civil, que gestionan la "
                 "mayoría de los centros, y fortalecer la oferta pública.",
                 "Realizar trabajo de campo para identificar iniciativas comunitarias y caracterizar la oferta disponible."],
                "no todas las personas adultas mayores requieren cuidados, y el tiempo a pie probablemente subestima "
                "sus dificultades de traslado.")
            + _ficha(
                "Personas con discapacidad", _dos("discapacidad"),
                ["Contar con datos actualizados sobre discapacidad, autonomía y necesidades de apoyo.",
                 "Ampliar la oferta de cercanía, con prioridad en los desiertos de cuidado.",
                 "Conocer la capacidad y la sostenibilidad de las organizaciones de la sociedad civil, que gestionan la "
                 "mayoría de los centros, y fortalecer la oferta pública.",
                 "Realizar trabajo de campo para identificar iniciativas comunitarias y caracterizar la oferta disponible."],
                "los datos son del Censo 2013, no informan sobre el nivel de autonomía y se analizan por segmento "
                "censal, por lo que no son directamente comparables con los de las otras poblaciones.")
            + "</div>"),
        mo.accordion({"Ver las cifras en una tabla": mo.md(
            "| Población | Municipio | Total | A más de 20 minutos o sin centros identificados | En desiertos de cuidado |\n"
            "|:---|:---|---:|---:|---:|\n" + _filas)}),
        nota("Nota: En Sensenti no se identificaron centros ni para personas adultas mayores ni para personas con "
             "discapacidad, pero los porcentajes de personas en desiertos de cuidado son muy distintos ("
             + pct(CIFRAS[("mayores", "Sensenti")]["desierto"], CIFRAS[("mayores", "Sensenti")]["personas"]) + " y "
             + pct(CIFRAS[("discapacidad", "Sensenti")]["desierto"], CIFRAS[("discapacidad", "Sensenti")]["personas"])
             + "). La diferencia se explica por el criterio de alta demanda y las diferencias en las unidades "
             "geográficas disponibles: mientras que para personas adultas mayores se divide la población en una "
             "grilla hexagonal, para discapacidad se utilizan los segmentos censales del Censo 2013, que acumulan "
             "en promedio mayor cantidad de personas que los hexágonos."),
        nota("La oferta y la población cambian con el tiempo: estas cifras deben actualizarse periódicamente para "
             "orientar decisiones."),
    ], gap=1.1)


@app.cell
def _(mo, seccion):
    # ---------------- DE DÓNDE VIENEN LOS DATOS ----------------
    # Diagrama de las tres etapas de la herramienta (oferta, demanda, accesibilidad) y de cómo se
    # combinan en los desiertos de cuidado. Solo describe las fuentes: las cifras están en las
    # secciones de resultados. HTML y CSS propios, sin imágenes.
    def _etapa(color, etapa, titulo, producto, fuentes):
        return (f"<div class='etapa' style='--c:{color}'><div class='paso'>{etapa}</div><h4>{titulo}</h4>"
                f"<div class='cifra'>{producto}</div><ul>" + "".join(f"<li>{f}</li>" for f in fuentes) + "</ul></div>")

    mo.vstack([
        seccion("De dónde vienen los datos",
                "La herramienta combina tres capas de información. Ninguna implicó trabajo de campo en esta "
                "primera etapa."),
        mo.Html(f"""
        <div class="flujo">
          <div class="etapas">
            {_etapa("#006EB5", "1 · Oferta", "Dónde están los centros de cuidado",
                    "Ubicación de cada centro y población que atiende",
                    ["Registros administrativos facilitados por SEDESOL: Secretaría de Educación, SEDESOL, SENAF, "
                     "SEMUJER y Alcaldía del Distrito Central", "Mapeo previo de UNICEF",
                     "Búsqueda automatizada en Google Places y OpenStreetMap"])}
            {_etapa("#172334", "2 · Demanda", "Dónde vive la población que puede requerir cuidados",
                    "Población por hexágono de unas 10 ha o por segmento censal",
                    ["Niñez de 0 a 5 años y personas adultas mayores: estimaciones de alta resolución de OCHA y Meta "
                     "(HDX, 2019)", "Personas con alguna discapacidad: Censo de Población y Vivienda 2013 (INE)"])}
            {_etapa("#238879", "3 · Accesibilidad", "Cuánto se tarda a pie hasta el centro más cercano",
                    "Minutos de caminata desde cada hexágono o segmento",
                    ["Red vial de OpenStreetMap, con la pendiente del terreno",
                     "Cálculo de rutas con UrbanPy (BID) y OSRM"])}
          </div>
          <div class="flecha" aria-hidden="true">↓</div>
          <div class="destino"><b>Desiertos de cuidado:</b> zonas con alta demanda potencial y sin un centro a
          20 minutos a pie, para cada población</div>
        </div>
        """),
    ], gap=1.0)


@app.cell
def _(mo, seccion):
    # ---------------- ALCANCES Y LÍMITES ----------------
    mo.vstack([
        seccion("Lo que este análisis no mide"),
        mo.Html("""
        <ol class="lista">
          <li>Los desiertos de cuidado miden solo brechas territoriales. Un hogar puede residir cerca de un centro
          que no tiene cupos disponibles, que resulta demasiado costoso o que no cumple los criterios de calidad
          necesarios. Esas brechas no se observan en estos mapas.</li>
          <li>La demanda es potencial. No toda la población de estos grupos requiere un servicio de cuidado ni
          buscará utilizarlo, y una parte importante de los cuidados se resuelve en las familias, en particular
          por el trabajo no remunerado de las mujeres.</li>
          <li>La oferta incluye solo lo que figura en registros administrativos y en fuentes en línea. Las
          iniciativas comunitarias de cuidado sin registro, que pueden tener un peso importante en zonas rurales
          como Sensenti, requieren trabajo de campo para ser identificadas.</li>
          <li>Las cifras de población son estimaciones: las de niñez y personas adultas mayores provienen de
          modelos basados en imágenes satelitales, que pueden fallar a escala de barrio, y las de personas con
          alguna discapacidad, del censo de 2013. Sirven para comparar zonas y orientar prioridades, no para
          dimensionar servicios persona por persona.</li>
          <li>El tiempo de viaje considera solo la caminata. No incluye el transporte público ni los costos de
          traslado, y supone la misma velocidad para todas las personas, lo que probablemente subestima las
          dificultades de las personas adultas mayores y de las personas con discapacidad.</li>
        </ol>
        """),
        ], gap=1.1)


@app.cell
def _(mo, seccion):
    # ---------------- METODOLOGÍA Y FUENTES ----------------
    # umbrales de alta demanda del cálculo original, sobre las unidades de los dos municipios juntos.
    # No se recalculan aquí: el de discapacidad incluye los segmentos sin población declarada, que
    # las capas del cuaderno no traen. Verificado contra las capas originales (2026-12-09).
    _umb = {"ninez": 10.66, "mayores": 17.0, "discapacidad": 5.08}

    def _dec(x):
        return f"{x:.1f}".replace(".", ",")

    mo.vstack([
        seccion("Metodología y fuentes"),
        mo.accordion({
            "Oferta de cuidados": mo.md("""
            La oferta articula 12 bases de registros administrativos solicitadas y facilitadas por
            SEDESOL, una base de un mapeo previo de UNICEF y la búsqueda automatizada de información
            pública en Google Maps (API de Google Places) y OpenStreetMap (API Overpass). Las fuentes
            se homologaron y se analizaron de manera superpuesta para detectar duplicados, con
            prioridad para los registros administrativos de las secretarías. Se construyó una base
            consolidada por población. Un mismo centro puede atender a más de una población.
            """),
            "Demanda de cuidados": mo.md("""
            Para niñas y niños de 0 a 5 años y personas adultas mayores (60 años y más) se usan las
            estimaciones de densidad de población de alta resolución de la Oficina de las Naciones
            Unidas para la Coordinación de Asuntos Humanitarios (OCHA) y Meta, publicadas en
            Humanitarian Data Exchange (HDX), con población estimada a 2019. Parten del último censo e
            incorporan proyecciones y análisis de imágenes satelitales. Se agregan en hexágonos de
            aproximadamente 10 hectáreas (H3, resolución 9), que tienen un tamaño homogéneo y facilitan
            la comparación de tiempos de viaje entre zonas.

            Para personas con alguna discapacidad se usa el Censo de Población y Vivienda 2013,
            procesado por el INE por segmento censal. Se considera persona con alguna discapacidad a
            quien respondió afirmativamente a alguna de las preguntas sobre limitaciones para moverse
            o caminar, usar manos o brazos, ver, oír, hablar, cuidarse a sí misma, retraso mental u
            otra deficiencia. Esto no informa sobre el nivel de autonomía ni sobre la necesidad de
            cuidados.
            """),
            "Tiempo de viaje": mo.md("""
            Para cada población se asigna el tipo de centro pertinente y se identifica, con el método
            de vecino más cercano, el centro más cercano al centro geométrico de cada hexágono o
            segmento censal. El tiempo de caminata se calcula con la librería UrbanPy del Banco
            Interamericano de Desarrollo y el servicio de rutas de OpenStreetMap (OSRM), que
            incorpora la red vial y la elevación del terreno. Las capas de origen truncan los tiempos
            muy largos (299 minutos para personas adultas mayores y 359 para personas con
            discapacidad).
            """),
            "Desiertos de cuidado": mo.md(f"""
            Una unidad (hexágono o segmento censal) es un desierto de cuidado cuando su demanda es igual
            o superior a un umbral de alta demanda y el centro más cercano que atiende a esa población
            está a más de 20 minutos a pie. El umbral de alta demanda se calcula sobre las unidades con
            datos de los dos municipios en conjunto:

            | Población | Criterio de alta demanda | Umbral (personas por unidad) |
            |:---|:---|---:|
            | Niñas y niños de 0 a 5 años | Mediana | {_dec(_umb['ninez'])} |
            | Personas adultas mayores | Media | {_dec(_umb['mayores'])} |
            | Personas con alguna discapacidad | Mediana | {_dec(_umb['discapacidad'])} |

            En el caso de la discapacidad, los segmentos censales tienen tamaños muy distintos y medir
            el tiempo desde el centro de un segmento rural extenso sobrestima el tiempo de viaje de
            buena parte de su población. Por eso, para los segmentos cuya superficie supera el
            percentil 70 se aumenta el umbral de 20 minutos según la fórmula:

            Ajuste = β × [log(1 + área del segmento) − log(1 + área umbral)] + γ × log(1 + densidad de población)

            donde β modula el efecto del tamaño del segmento por encima del área umbral y γ, el de la
            densidad. Las cifras de discapacidad de esta página corresponden a este cálculo ajustado,
            que es el que se presentó en el informe del piloto.

            Como en todo el análisis, los desiertos de cuidado identifican brechas territoriales y no
            consideran cupos, costos ni calidad de los servicios.
            """),
        }),
    ], gap=0.6)


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
