# modules/proyeccion_multiple/componentes/filtros_pm/filtros_pm.py
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
import dash


def filtros_pm_layout(prefijo=""):
    return html.Div([
        html.Div([

            # Empresa
            html.Div([
                html.Label("Empresa", style={
                    "fontSize": "11px",
                    "color": "var(--color-text-secondary)",
                    "marginBottom": "4px"
                }),
                dcc.Dropdown(
                    id=f"{prefijo}pm-empresa",
                    options=[],
                    value=None,
                    placeholder="Empresa...",
                    clearable=False,
                    style={"minWidth": "160px"}
                )
            ], style={"display": "flex", "flexDirection": "column"}),

            # Sector
            html.Div([
                html.Label("Sector", style={
                    "fontSize": "11px",
                    "color": "var(--color-text-secondary)",
                    "marginBottom": "4px"
                }),
                dcc.Dropdown(
                    id=f"{prefijo}pm-sector",
                    options=[],
                    value=None,
                    placeholder="Sector...",
                    clearable=False,
                    disabled=True,
                    style={"minWidth": "110px"}
                )
            ], style={"display": "flex", "flexDirection": "column"}),

            # Corrida multi
            html.Div([
                html.Label("Corrida", style={
                    "fontSize": "11px",
                    "color": "var(--color-text-secondary)",
                    "marginBottom": "4px"
                }),
                dcc.Dropdown(
                    id=f"{prefijo}pm-corrida",
                    options=[],
                    value=None,
                    placeholder="Corrida...",
                    clearable=True,
                    disabled=True,
                    multi=True,
                    style={"minWidth": "200px"}
                )
            ], style={"display": "flex", "flexDirection": "column"}),

            # Switch solo activas
            html.Div([
                html.Label("\u00a0", style={
                    "fontSize": "11px",
                    "marginBottom": "4px"
                }),
                dbc.Checklist(
                    id=f"{prefijo}pm-solo-activas",
                    options=[{"label": "Solo activas", "value": True}],
                    value=[True],
                    switch=True,
                    style={"fontSize": "12px"}
                )
            ], style={"display": "flex", "flexDirection": "column"}),

            # Botón Consultar
            html.Div([
                html.Label("\u00a0", style={
                    "fontSize": "11px",
                    "marginBottom": "4px"
                }),
                dbc.Button([
                    html.I(className="fas fa-search me-2"),
                    "Consultar"
                ],
                    id=f"{prefijo}pm-btn-consultar",
                    color="primary",
                    n_clicks=0,
                    disabled=True
                )
            ], style={"display": "flex", "flexDirection": "column"}),

        ], style={
            "display": "flex",
            "gap": "12px",
            "flexWrap": "wrap",
            "alignItems": "flex-end"
        }),

        dcc.Store(id=f"{prefijo}pm-store-consulta"),

    ], style={
        "background": "var(--color-background-card, #fff)",
        "border": "1px solid var(--color-border, #E2E6EA)",
        "borderRadius": "8px",
        "padding": "12px 14px",
        "marginBottom": "12px",
        "boxShadow": "0 1px 4px rgba(0,0,0,0.07)"
    })


def filtros_pm_callbacks(app, prefijo="", orquestador=None):

    # CB1 — poblar empresas al cargar
    @app.callback(
        Output(f"{prefijo}pm-empresa", "options"),
        Input(f"{prefijo}pm-empresa", "id"),
        prevent_initial_call=False
    )
    def poblar_empresas(_):
        if orquestador is None:
            return []
        return orquestador.obtener_empresas()

    # CB2 — empresa → sector, limpia corrida y botón
    @app.callback(
        Output(f"{prefijo}pm-sector",       "options"),
        Output(f"{prefijo}pm-sector",       "value"),
        Output(f"{prefijo}pm-sector",       "disabled"),
        Output(f"{prefijo}pm-corrida",      "options"),
        Output(f"{prefijo}pm-corrida",      "value"),
        Output(f"{prefijo}pm-corrida",      "disabled"),
        Output(f"{prefijo}pm-btn-consultar","disabled"),
        Input(f"{prefijo}pm-empresa", "value"),
        prevent_initial_call=True
    )
    def on_empresa(empresa):
        if not empresa or orquestador is None:
            return [], None, True, [], None, True, True
        sectores = orquestador.obtener_sectores(empresa)
        return sectores, None, False, [], None, True, True

    # CB3 — sector + switch → corridas todas pre-seleccionadas
    @app.callback(
        Output(f"{prefijo}pm-corrida", "options",           allow_duplicate=True),
        Output(f"{prefijo}pm-corrida", "value",             allow_duplicate=True),
        Output(f"{prefijo}pm-corrida", "disabled",          allow_duplicate=True),
        Output(f"{prefijo}pm-btn-consultar", "disabled",    allow_duplicate=True),
        Input(f"{prefijo}pm-sector",        "value"),
        Input(f"{prefijo}pm-solo-activas",  "value"),
        State(f"{prefijo}pm-empresa",       "value"),
        prevent_initial_call=True
    )
    def on_sector_o_switch(sector, solo_activas, empresa):
        if not sector or not empresa or orquestador is None:
            return [], None, True, True
        solo = bool(solo_activas)
        corridas = orquestador.obtener_corridas_activas(
            empresa, sector, solo_activas=solo
        )
        if not corridas:
            return [], None, True, True
        valores = [c["value"] for c in corridas]
        return corridas, valores, False, False

    # CB4 — btn consultar → dispara store
    @app.callback(
        Output(f"{prefijo}pm-store-consulta", "data"),
        Input(f"{prefijo}pm-btn-consultar",   "n_clicks"),
        State(f"{prefijo}pm-empresa",         "value"),
        State(f"{prefijo}pm-sector",          "value"),
        State(f"{prefijo}pm-corrida",         "value"),
        State(f"{prefijo}pm-solo-activas",    "value"),
        prevent_initial_call=True
    )
    def on_consultar(n, empresa, sector, corridas, solo_activas):
        if not n or not empresa or not sector or not corridas:
            return dash.no_update
        return {
            "empresa":      empresa,
            "sector":       sector,
            "corridas":     corridas if isinstance(corridas, list) else [corridas],
            "solo_activas": bool(solo_activas)
        }