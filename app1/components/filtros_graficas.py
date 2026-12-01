# components/filtros_graficas.py
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
import dash


def filtros_graficas_layout(prefijo=""):
    return html.Div([
        html.Div([
            # Empresa
            html.Div([
                html.Label("Empresa", style={"fontSize": "11px",
                           "color": "var(--color-text-secondary)",
                           "marginBottom": "4px"}),
                dcc.Dropdown(id=f"{prefijo}fg-empresa", options=[],
                             value=None, placeholder="Empresa...",
                             clearable=True, style={"minWidth": "180px"})
            ], style={"display": "flex", "flexDirection": "column"}),

            # Sector
            html.Div([
                html.Label("Sector", style={"fontSize": "11px",
                           "color": "var(--color-text-secondary)",
                           "marginBottom": "4px"}),
                dcc.Dropdown(id=f"{prefijo}fg-sector", options=[],
                             value=None, placeholder="Sector...",
                             clearable=True, disabled=True,
                             style={"minWidth": "120px"})
            ], style={"display": "flex", "flexDirection": "column"}),

            # Corrida
            html.Div([
                html.Label("Corrida", style={"fontSize": "11px",
                           "color": "var(--color-text-secondary)",
                           "marginBottom": "4px"}),
                dcc.Dropdown(id=f"{prefijo}fg-corrida", options=[],
                             value=None, placeholder="Corrida...",
                             clearable=True, disabled=True,
                             style={"minWidth": "120px"})
            ], style={"display": "flex", "flexDirection": "column"}),

            # Piscina — multi
            html.Div([
                html.Label("Piscina", style={"fontSize": "11px",
                           "color": "var(--color-text-secondary)",
                           "marginBottom": "4px"}),
                dcc.Dropdown(id=f"{prefijo}fg-piscina", options=[],
                             value=None, placeholder="Piscina...",
                             clearable=True, disabled=True, multi=True,
                             style={"minWidth": "150px"})
            ], style={"display": "flex", "flexDirection": "column"}),

            # Solo activas
            html.Div([
                html.Label("\u00a0", style={"fontSize": "11px",
                           "marginBottom": "4px"}),
                dbc.Checklist(
                    id=f"{prefijo}fg-solo-activas",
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
                           id=f"{prefijo}fg-btn-consultar",
                           color="primary", n_clicks=0, disabled=True)
            ], style={"display": "flex", "flexDirection": "column"}),

        ], style={"display": "flex", "gap": "10px",
                  "flexWrap": "wrap", "alignItems": "flex-end"}),

        dcc.Store(id=f"{prefijo}fg-trigger"),
    ])


def filtros_graficas_callbacks(app, prefijo="", orquestador=None):

    # CALLBACK 1 — Poblar empresas
    @app.callback(
        Output(f"{prefijo}fg-empresa", "options"),
        Input(f"{prefijo}fg-empresa", "id"),
        prevent_initial_call=False
    )
    def poblar_empresas(_):
        if orquestador is None:
            return []
        return orquestador.obtener_empresas()

    # CALLBACK 2 — Empresa → habilita y puebla sector
    @app.callback(
        Output(f"{prefijo}fg-sector", "options"),
        Output(f"{prefijo}fg-sector", "value"),
        Output(f"{prefijo}fg-sector", "disabled"),
        Output(f"{prefijo}fg-corrida", "value"),
        Output(f"{prefijo}fg-corrida", "disabled"),
        Output(f"{prefijo}fg-piscina", "value"),
        Output(f"{prefijo}fg-piscina", "disabled"),
        Output(f"{prefijo}fg-btn-consultar", "disabled"),
        Input(f"{prefijo}fg-empresa", "value"),
        prevent_initial_call=True
    )
    def poblar_sectores(empresa):
        if not empresa or orquestador is None:
            return [], None, True, None, True, None, True, True
        opciones = orquestador.obtener_sectores(empresa)
        return opciones, None, False, None, True, None, True, True

    # CALLBACK 3 — Sector → habilita y puebla corrida
    @app.callback(
        Output(f"{prefijo}fg-corrida", "options"),
        Output(f"{prefijo}fg-corrida", "value", allow_duplicate=True),
        Output(f"{prefijo}fg-corrida", "disabled", allow_duplicate=True),
        Output(f"{prefijo}fg-piscina", "value", allow_duplicate=True),
        Output(f"{prefijo}fg-piscina", "disabled", allow_duplicate=True),
        Output(f"{prefijo}fg-btn-consultar", "disabled", allow_duplicate=True),
        Input(f"{prefijo}fg-sector", "value"),
        Input(f"{prefijo}fg-solo-activas", "value"),
        State(f"{prefijo}fg-empresa", "value"),
        prevent_initial_call=True
    )
    def poblar_corridas(sector, solo_activas, empresa):
        if not all([empresa, sector]) or orquestador is None:
            return [], None, True, None, True, True
        solo = bool(solo_activas)
        opciones = orquestador.obtener_corridas(empresa, sector, solo)
        return opciones, None, False, None, True, True

    # CALLBACK 4 — Corrida → habilita y puebla piscina
    @app.callback(
        Output(f"{prefijo}fg-piscina", "options"),
        Output(f"{prefijo}fg-piscina", "value", allow_duplicate=True),
        Output(f"{prefijo}fg-piscina", "disabled", allow_duplicate=True),
        Output(f"{prefijo}fg-btn-consultar", "disabled", allow_duplicate=True),
        Input(f"{prefijo}fg-corrida", "value"),
        Input(f"{prefijo}fg-solo-activas", "value"),
        State(f"{prefijo}fg-empresa", "value"),
        State(f"{prefijo}fg-sector", "value"),
        prevent_initial_call=True
    )
    def poblar_piscinas(corrida, solo_activas, empresa, sector):
        if not all([empresa, sector, corrida]) or orquestador is None:
            return [], None, True, True
        solo = bool(solo_activas)
        opciones = orquestador.obtener_piscinas(empresa, sector, corrida, solo)
        return opciones, None, False, True

    # CALLBACK 5 — Piscina seleccionada → habilita consultar
    @app.callback(
        Output(f"{prefijo}fg-btn-consultar", "disabled", allow_duplicate=True),
        Input(f"{prefijo}fg-piscina", "value"),
        prevent_initial_call=True
    )
    def habilitar_consultar(piscinas):
        if not piscinas:
            return True
        return False

    # CALLBACK 6 — Consultar → dispara trigger
    @app.callback(
        Output(f"{prefijo}fg-trigger", "data"),
        Input(f"{prefijo}fg-btn-consultar", "n_clicks"),
        State(f"{prefijo}fg-empresa", "value"),
        State(f"{prefijo}fg-sector", "value"),
        State(f"{prefijo}fg-corrida", "value"),
        State(f"{prefijo}fg-piscina", "value"),
        State(f"{prefijo}fg-solo-activas", "value"),
        prevent_initial_call=True
    )
    def disparar_consulta(n, empresa, sector, corrida, piscinas, solo_activas):
        if not all([empresa, sector, corrida, piscinas]):
            return dash.no_update
        return {
            "empresa": empresa,
            "sector": sector,
            "corrida": corrida,
            "piscinas": piscinas if isinstance(piscinas, list) else [piscinas],
            "solo_activas": bool(solo_activas)
        }