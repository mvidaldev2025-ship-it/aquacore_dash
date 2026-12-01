# modules/compras_k/componentes/dashboard_reporte/filtro_sectores/filtro_sectores.py
from dash import html, dcc, Input, Output
from sqlalchemy import select, distinct
from database.db import get_session
from database.models_tablas import compras_kardex


def filtro_sectores_layout(prefijo=""):
    return html.Div([
        html.Label("Sectores", style={"fontSize": "11px",
                   "color": "var(--color-text-secondary)", "marginBottom": "4px"}),
        dcc.Dropdown(id=f"{prefijo}fs-sectores", options=[], value=[],
                     multi=True, placeholder="Todos...",
                     style={"minWidth": "260px"}),
        dcc.Store(id=f"{prefijo}fs-store-sectores"),
    ], style={"display": "flex", "flexDirection": "column"})


def _obtener_sectores_por_empresas(empresas: list) -> list:
    with get_session() as session:
        q = select(distinct(compras_kardex.c.sector)).order_by(
            compras_kardex.c.sector.asc()
        )
        if empresas:
            q = q.where(compras_kardex.c.empresa.in_(empresas))
        r = session.execute(q).fetchall()
        return [x[0] for x in r if x[0] is not None]


def filtro_sectores_callbacks(app, prefijo=""):

    @app.callback(
        Output(f"{prefijo}fs-sectores", "options"),
        Output(f"{prefijo}fs-sectores", "value"),
        Input(f"{prefijo}fe-store-empresas", "data"),
        prevent_initial_call=False
    )
    def poblar_sectores(empresas_store):
        empresas = (empresas_store or {}).get("empresas", [])
        if not empresas:
            return [], []
        sectores = _obtener_sectores_por_empresas(empresas)
        opciones = [{"label": s, "value": s} for s in sectores]
        return opciones, sectores

    @app.callback(
        Output(f"{prefijo}fs-store-sectores", "data"),
        Input(f"{prefijo}fs-sectores", "value"),
        prevent_initial_call=False
    )
    def actualizar_store(sectores):
        return {"sectores": sectores or []}