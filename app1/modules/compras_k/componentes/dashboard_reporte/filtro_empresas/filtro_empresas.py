from dash import html, dcc, Input, Output
from sqlalchemy import select, distinct
from database.db import get_session
from database.models_tablas import compras_kardex


def filtro_empresas_layout(prefijo=""):
    return html.Div([
        html.Label("Empresas", style={"fontSize": "11px",
                   "color": "var(--color-text-secondary)", "marginBottom": "4px"}),
        dcc.Dropdown(id=f"{prefijo}fe-empresas", options=[], value=[],
                     multi=True, placeholder="Todas...",
                     style={"minWidth": "260px"}),
        dcc.Store(id=f"{prefijo}fe-store-empresas"),
    ], style={"display": "flex", "flexDirection": "column"})


def _obtener_empresas():
    with get_session() as session:
        r = session.execute(
            select(distinct(compras_kardex.c.empresa))
            .order_by(compras_kardex.c.empresa.asc())
        ).fetchall()
        print("empresas encontradas:", r)
        return [x[0] for x in r if x[0] is not None]


def filtro_empresas_callbacks(app, prefijo=""):

    @app.callback(
        Output(f"{prefijo}fe-empresas", "options"),
        Output(f"{prefijo}fe-empresas", "value"),
        Input(f"{prefijo}fe-empresas", "id"),
        prevent_initial_call=False
    )
    def poblar_empresas(_):
        empresas = _obtener_empresas()
        return [{"label": e, "value": e} for e in empresas], empresas

    @app.callback(
        Output(f"{prefijo}fe-store-empresas", "data"),
        Input(f"{prefijo}fe-empresas", "value"),
        prevent_initial_call=False
    )
    def actualizar_store(empresas):
        return {"empresas": empresas or []}
    
    
    
import sqlalchemy
print(sqlalchemy.__version__)