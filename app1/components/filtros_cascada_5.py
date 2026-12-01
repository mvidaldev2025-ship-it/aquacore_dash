# components/filtros_cascada_5.py
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
import dash


def filtros_cascada_5_layout(prefijo=""):
    labels = ["Empresa", "Sector", "Fecha de corte", "Corrida", "Piscina"]

    dropdowns = []
    for i, label in enumerate(labels):
        ancho = "180px" if i == 0 else "150px" if i == 2 else "150px"
        dropdowns.append(
            html.Div([
                html.Label(label, style={"fontSize": "11px",
                                         "color": "var(--color-text-secondary)",
                                         "marginBottom": "4px"}),
                dcc.Dropdown(
                    id=f"{prefijo}filtro-{i}",
                    options=[],
                    value=None,
                    placeholder=f"{label}...",
                    clearable=True,
                    style={"minWidth": ancho}
                )
            ], style={"display": "flex", "flexDirection": "column"})
        )

    dropdowns.append(
        html.Div([
            html.Label("\u00a0", style={"fontSize": "11px", "marginBottom": "4px"}),
            dbc.Button([
                html.I(className="fas fa-search me-2"),
                "Consultar"
            ], id=f"{prefijo}btn-consultar",
               color="primary",
               n_clicks=0)
        ], style={"display": "flex", "flexDirection": "column"})
    )

    return html.Div([
        html.Div(dropdowns,
                 style={"display": "flex", "gap": "10px",
                        "flexWrap": "wrap", "alignItems": "flex-end"}),
        dcc.Store(id=f"{prefijo}trigger-consulta"),
    ])


def filtros_cascada_5_callbacks(app, prefijo="", orquestador=None):

    @app.callback(
        Output(f"{prefijo}filtro-0", "options"),
        Input(f"{prefijo}filtro-0", "id"),
        prevent_initial_call=False
    )
    def poblar_empresas(_):
        if orquestador is None:
            return []
        return orquestador.obtener_empresas()

    @app.callback(
        Output(f"{prefijo}filtro-1", "options"),
        Output(f"{prefijo}filtro-1", "value"),
        Input(f"{prefijo}filtro-0", "value"),
        prevent_initial_call=True
    )
    def poblar_sectores(empresa):
        if not empresa or orquestador is None:
            return [], None
        return orquestador.obtener_sectores(empresa), None

    @app.callback(
        Output(f"{prefijo}filtro-2", "options"),
        Output(f"{prefijo}filtro-2", "value"),
        Input(f"{prefijo}filtro-1", "value"),
        State(f"{prefijo}filtro-0", "value"),
        prevent_initial_call=True
    )
    def poblar_fechas(sector, empresa):
        if not empresa or not sector or orquestador is None:
            return [], None
        return orquestador.obtener_fechas_corte(empresa, sector), None

    @app.callback(
        Output(f"{prefijo}filtro-3", "options"),
        Output(f"{prefijo}filtro-3", "value"),
        Input(f"{prefijo}filtro-2", "value"),
        State(f"{prefijo}filtro-0", "value"),
        State(f"{prefijo}filtro-1", "value"),
        prevent_initial_call=True
    )
    def poblar_corridas(fecha_corte, empresa, sector):
        if not all([empresa, sector, fecha_corte]) or orquestador is None:
            return [], None
        return orquestador.obtener_corridas(empresa, sector, fecha_corte), None

    @app.callback(
        Output(f"{prefijo}filtro-4", "options"),
        Output(f"{prefijo}filtro-4", "value"),
        Input(f"{prefijo}filtro-3", "value"),
        State(f"{prefijo}filtro-0", "value"),
        State(f"{prefijo}filtro-1", "value"),
        State(f"{prefijo}filtro-2", "value"),
        prevent_initial_call=True
    )
    def poblar_piscinas(corrida, empresa, sector, fecha_corte):
        if not all([empresa, sector, fecha_corte, corrida]) or orquestador is None:
            return [], None
        opciones = orquestador.obtener_piscinas(empresa, sector, fecha_corte, corrida)
        # Total Lote por defecto
        valor_default = "Total Lote" if any(
            o["value"] == "Total Lote" for o in opciones
        ) else None
        return opciones, valor_default

    @app.callback(
        Output(f"{prefijo}trigger-consulta", "data"),
        Input(f"{prefijo}btn-consultar", "n_clicks"),
        State(f"{prefijo}filtro-0", "value"),
        State(f"{prefijo}filtro-1", "value"),
        State(f"{prefijo}filtro-2", "value"),
        State(f"{prefijo}filtro-3", "value"),
        State(f"{prefijo}filtro-4", "value"),
        prevent_initial_call=True
    )
    def disparar_consulta(n, empresa, sector, fecha_corte, corrida, piscina):
        if not all([empresa, sector, fecha_corte, corrida, piscina]):
            return dash.no_update
        return {
            "empresa": empresa,
            "sector": sector,
            "fecha_corte": fecha_corte,
            "corrida": corrida,
            "piscina": piscina
        }

    @app.callback(
        Output(f"{prefijo}cards-container", "children"),
        Input(f"{prefijo}trigger-consulta", "data"),
        prevent_initial_call=True
    )
    def generar_cards(trigger_data):
        if not trigger_data:
            return dash.no_update
        try:
            registro, estandares = orquestador.consultar(
                empresa=trigger_data["empresa"],
                sector=trigger_data["sector"],
                fecha_corte=trigger_data["fecha_corte"],
                corrida=trigger_data["corrida"],
                piscina=trigger_data["piscina"]
            )
            if not registro:
                return html.P("No hay datos para los filtros seleccionados.",
                              className="text-muted")
            
            cards = orquestador.construir_cards(registro, estandares)
            proporcion = orquestador.construir_proporcion(registro)
            return html.Div([
                cards,
                html.Hr(style={"margin": "1.5rem 0"}),
                proporcion
                ])

            

        except Exception as e:
            print(f"[ERROR cards]: {str(e)}")
            return html.P(f"Error: {str(e)}", style={"color": "red"})