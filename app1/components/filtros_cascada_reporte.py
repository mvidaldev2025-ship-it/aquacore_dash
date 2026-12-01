# components/filtros_cascada.py
from dash import html, dcc, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import dash
import time


def filtros_cascada_reporte_layout(prefijo="", labels=None):
    """
    prefijo : str  — prefijo unico para los ids
    labels  : list — etiquetas de los filtros en orden
                     default: ["Empresa", "Sector", "Fecha de corte"]
    """
    if labels is None:
        labels = ["Empresa", "Sector", "Fecha de corte"]

    dropdowns = []
    for i, label in enumerate(labels):
        ancho="200px" if i==0 else "160px"
        dropdowns.append(
            html.Div([
                html.Label(label, style={"fontSize": "12px",
                                         "color": "var(--color-text-secondary)",
                                         "marginBottom": "4px"}),
                dcc.Dropdown(
                    id=f"{prefijo}filtro-{i}",
                    options=[],
                    value=None,
                    placeholder=f"Selecciona {label.lower()}...",
                    clearable=True,
                    style={"minWidth":  ancho, "maxWidth": ancho}
                )
            ], style={"display": "flex", "flexDirection": "column"})
        )

    dropdowns.append(
        html.Div([
            html.Label("\u00a0", style={"fontSize": "12px", "marginBottom": "4px"}),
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
                 style={"display": "flex", "gap": "12px",
                        "flexWrap": "wrap", "alignItems": "flex-end"}),
        dcc.Store(id=f"{prefijo}filtros-store"),
        dcc.Store(id=f"{prefijo}trigger-consulta"),
    ])


def filtros_cascada_reporte_callbacks(app, prefijo="", orquestador=None):

    # CALLBACK 1 — Poblar filtro 0 (empresa) al cargar
    @app.callback(
        Output(f"{prefijo}filtro-0", "options"),
        Input(f"{prefijo}filtro-0", "id"),
        prevent_initial_call=False
    )
    def poblar_empresas(_):
        if orquestador is None:
            return []
        return orquestador.obtener_empresas()

    # CALLBACK 2 — Filtro 1 (sector) depende de filtro 0 (empresa)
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

    # CALLBACK 3 — Filtro 2 (fecha corte) depende de filtro 0 y 1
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

    # CALLBACK 4 — Botón consultar dispara la consulta
    @app.callback(
        Output(f"{prefijo}trigger-consulta", "data"),
        Input(f"{prefijo}btn-consultar", "n_clicks"),
        State(f"{prefijo}filtro-0", "value"),
        State(f"{prefijo}filtro-1", "value"),
        State(f"{prefijo}filtro-2", "value"),
        prevent_initial_call=True
    )
    def disparar_consulta(n, empresa, sector, fecha_corte):
        if not empresa or not sector or not fecha_corte:
            return dash.no_update
        return {
            "empresa": empresa,
            "sector": sector,
            "fecha_corte": fecha_corte
        }
    # CALLBACK 5 — Consultar y llenar el store del grid
# CALLBACK 5 — Consultar y generar subtabs por corrida
    @app.callback(
        Output(f"{prefijo}subtabs-container", "children"),
        Input(f"{prefijo}trigger-consulta", "data"),
        prevent_initial_call=True
        ) 
    
    def generar_subtabs(trigger_data):
        if not trigger_data:
            return dash.no_update
        try:
            diccionario = orquestador.consultar(
                empresa=trigger_data["empresa"],
                sector=trigger_data["sector"],
                fecha_corte=trigger_data["fecha_corte"]
                )
            if not diccionario:
                return html.P("No hay datos.", className="text-muted mt-3")
            tabs = []
            for corrida, df in diccionario.items():
                tabla = orquestador.construir_tabla(df)
                tabs.append(
                    dbc.Tab(label=corrida, tab_id=f"subtab-{corrida}",
                            children=[
                                dbc.Container([tabla], fluid=True)
                                ])
                    )
            return dbc.Tabs(
                tabs,
                active_tab=f"subtab-{list(diccionario.keys())[0]}",
                key=str(time.time())
                )
        except Exception as e:
            print(f"[ERROR generar_subtabs]: {str(e)}")
            return html.P(f"Error: {str(e)}", style={"color": "red"})
    