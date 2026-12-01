# components/proyecciones/filtros_proyecciones.py
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
import dash


def filtros_proyecciones_layout(prefijo=""):
    return html.Div([
        html.Div([
            # Empresa
            html.Div([
                html.Label("Empresa", style={"fontSize": "11px",
                           "color": "var(--color-text-secondary)",
                           "marginBottom": "4px"}),
                dcc.Dropdown(id=f"{prefijo}proy-empresa", options=[],
                             value=None, placeholder="Empresa...",
                             style={"minWidth": "180px"})
            ], style={"display": "flex", "flexDirection": "column"}),

            # Sector
            html.Div([
                html.Label("Sector", style={"fontSize": "11px",
                           "color": "var(--color-text-secondary)",
                           "marginBottom": "4px"}),
                dcc.Dropdown(id=f"{prefijo}proy-sector", options=[],
                             value=None, placeholder="Sector...",
                             disabled=True, style={"minWidth": "100px"})
            ], style={"display": "flex", "flexDirection": "column"}),

            # Corrida
            html.Div([
                html.Label("Corrida", style={"fontSize": "11px",
                           "color": "var(--color-text-secondary)",
                           "marginBottom": "4px"}),
                dcc.Dropdown(id=f"{prefijo}proy-corrida", options=[],
                             value=None, placeholder="Corrida...",
                             disabled=True, style={"minWidth": "110px"})
            ], style={"display": "flex", "flexDirection": "column"}),

            # Piscina — single
            html.Div([
                html.Label("Piscina", style={"fontSize": "11px",
                           "color": "var(--color-text-secondary)",
                           "marginBottom": "4px"}),
                dcc.Dropdown(id=f"{prefijo}proy-piscina", options=[],
                             value=None, placeholder="Piscina...",
                             disabled=True, multi=False,
                             style={"minWidth": "100px"})
            ], style={"display": "flex", "flexDirection": "column"}),

            # Solo activas
            html.Div([
                html.Label("\u00a0", style={"fontSize": "11px",
                           "marginBottom": "4px"}),
                dbc.Checklist(
                    id=f"{prefijo}proy-solo-activas",
                    options=[{"label": "Solo activas", "value": True}],
                    value=[True],
                    switch=True,
                    style={"fontSize": "12px"}
                )
            ], style={"display": "flex", "flexDirection": "column"}),

            # Consultar
            html.Div([
                html.Label("\u00a0", style={"fontSize": "11px",
                           "marginBottom": "4px"}),
                dbc.Button([html.I(className="fas fa-search me-2"), "Consultar"],
                           id=f"{prefijo}proy-btn-consultar",
                           color="primary", n_clicks=0, disabled=True)
            ], style={"display": "flex", "flexDirection": "column"}),

        ], style={"display": "flex", "gap": "10px",
                  "flexWrap": "wrap", "alignItems": "flex-end"}),

        dcc.Store(id=f"{prefijo}proy-trigger"),
    ])


def filtros_proyecciones_callbacks(app, prefijo="", orquestador=None):

    @app.callback(
        Output(f"{prefijo}proy-empresa", "options"),
        Input(f"{prefijo}proy-empresa", "id"),
        prevent_initial_call=False
    )
    def poblar_empresas(_):
        return orquestador.obtener_empresas() if orquestador else []

    @app.callback(
        Output(f"{prefijo}proy-sector", "options"),
        Output(f"{prefijo}proy-sector", "value"),
        Output(f"{prefijo}proy-sector", "disabled"),
        Output(f"{prefijo}proy-corrida", "value"),
        Output(f"{prefijo}proy-corrida", "disabled"),
        Output(f"{prefijo}proy-piscina", "value"),
        Output(f"{prefijo}proy-piscina", "disabled"),
        Output(f"{prefijo}proy-btn-consultar", "disabled"),
        Input(f"{prefijo}proy-empresa", "value"),
        prevent_initial_call=True
    )
    def poblar_sectores(empresa):
        if not empresa:
            return [], None, True, None, True, None, True, True
        return orquestador.obtener_sectores(empresa), None, False, None, True, None, True, True

    @app.callback(
        Output(f"{prefijo}proy-corrida", "options"),
        Output(f"{prefijo}proy-corrida", "value", allow_duplicate=True),
        Output(f"{prefijo}proy-corrida", "disabled", allow_duplicate=True),
        Output(f"{prefijo}proy-piscina", "value", allow_duplicate=True),
        Output(f"{prefijo}proy-piscina", "disabled", allow_duplicate=True),
        Output(f"{prefijo}proy-btn-consultar", "disabled", allow_duplicate=True),
        Input(f"{prefijo}proy-sector", "value"),
        Input(f"{prefijo}proy-solo-activas", "value"),
        State(f"{prefijo}proy-empresa", "value"),
        prevent_initial_call=True
    )
    def poblar_corridas(sector, solo_activas, empresa):
        if not all([empresa, sector]):
            return [], None, True, None, True, True
        solo = bool(solo_activas)
        return orquestador.obtener_corridas(empresa, sector, solo), None, False, None, True, True

    @app.callback(
        Output(f"{prefijo}proy-piscina", "options"),
        Output(f"{prefijo}proy-piscina", "value", allow_duplicate=True),
        Output(f"{prefijo}proy-piscina", "disabled", allow_duplicate=True),
        Output(f"{prefijo}proy-btn-consultar", "disabled", allow_duplicate=True),
        Input(f"{prefijo}proy-corrida", "value"),
        Input(f"{prefijo}proy-solo-activas", "value"),
        State(f"{prefijo}proy-empresa", "value"),
        State(f"{prefijo}proy-sector", "value"),
        prevent_initial_call=True
    )
    def poblar_piscinas(corrida, solo_activas, empresa, sector):
        if not all([empresa, sector, corrida]):
            return [], None, True, True
        solo = bool(solo_activas)
        return orquestador.obtener_piscinas(empresa, sector, corrida, solo), None, False, True

    @app.callback(
        Output(f"{prefijo}proy-btn-consultar", "disabled", allow_duplicate=True),
        Input(f"{prefijo}proy-piscina", "value"),
        prevent_initial_call=True
    )
    def habilitar_consultar(piscina):
        return not bool(piscina)

    @app.callback(
        Output(f"{prefijo}proy-trigger", "data"),
        Input(f"{prefijo}proy-btn-consultar", "n_clicks"),
        State(f"{prefijo}proy-empresa", "value"),
        State(f"{prefijo}proy-sector", "value"),
        State(f"{prefijo}proy-corrida", "value"),
        State(f"{prefijo}proy-piscina", "value"),
        State(f"{prefijo}proy-solo-activas", "value"),
        prevent_initial_call=True
    )
    def disparar_trigger(n, empresa, sector, corrida, piscina, solo_activas):
        if not all([empresa, sector, corrida, piscina]):
            return dash.no_update
        return {
            "empresa":      empresa,
            "sector":       sector,
            "corrida":      corrida,
            "piscina":      piscina,
            "solo_activas": bool(solo_activas)
        }