from dash import html, dcc, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import dash


def boton_guardar_bd_k_layout(prefijo=""):
    return html.Div([

        dbc.Button([
            html.I(className="fas fa-save me-2"), "Guardar en BD"
        ], id=f"{prefijo}bgbd-btn-guardar", color="dark", size="sm", n_clicks=0),

        dcc.Loading(
            type="circle", fullscreen=True,
            style={"backgroundColor": "rgba(255,255,255,0.7)"},
            children=html.Div(id=f"{prefijo}bgbd-loading-output")
        ),

        dbc.Modal([
            dbc.ModalHeader([
                html.I(className="fas fa-exclamation-triangle me-2 text-warning"),
                html.H5("Confirmar guardado")
            ]),
            dbc.ModalBody([
                html.Div(id=f"{prefijo}bgbd-resumen")
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}bgbd-btn-cancelar",
                           color="secondary", className="me-2"),
                dbc.Button([
                    html.I(className="fas fa-check me-2"), "Confirmar"
                ], id=f"{prefijo}bgbd-btn-confirmar", color="success")
            ])
        ], id=f"{prefijo}bgbd-modal", is_open=False),

        html.Div(id=f"{prefijo}bgbd-feedback",
                 style={"marginTop": "8px", "fontSize": "13px"}),

        dcc.Store(id=f"{prefijo}bgbd-trigger"),
        dcc.Store(id=f"{prefijo}bgbd-store-resultado"),

    ], style={"display": "inline-block"})


def boton_guardar_bd_k_callbacks(app, prefijo="", orquestador=None):

    @app.callback(
        Output(f"{prefijo}bgbd-modal", "is_open"),
        Output(f"{prefijo}bgbd-resumen", "children"),
        Output(f"{prefijo}bgbd-trigger", "data"),
        Input(f"{prefijo}bgbd-btn-guardar", "n_clicks"),
        Input(f"{prefijo}bgbd-btn-cancelar", "n_clicks"),
        Input(f"{prefijo}bgbd-btn-confirmar", "n_clicks"),
        State(f"{prefijo}grid-k-store-editado", "data"),
        State(f"{prefijo}bce-store-resultado", "data"),
        State(f"{prefijo}bgbd-modal", "is_open"),
        prevent_initial_call=True
    )
    def controlar_modal(n_guardar, n_cancelar, n_confirmar,
                        store_editado, store_carga, modal_open):
        triggered = callback_context.triggered_id
        print(triggered)
        print(store_editado)
        print(store_carga)
        store_data = store_editado if store_editado and len(store_editado) > 0 else store_carga if store_carga and len(store_carga) > 0 else None

        if triggered == f"{prefijo}bgbd-btn-guardar":
            if not store_data or len(store_data) == 0:
                return False, "No hay datos en el grid.", dash.no_update
            total = len(store_data)
            resumen = html.Div([
                html.P(f"Se procesaran {total} registros."),
                html.P("Los RUC existentes se actualizaran, los nuevos se insertaran.",
                       className="text-muted small")
            ])
            return True, resumen, dash.no_update

        elif triggered == f"{prefijo}bgbd-btn-cancelar":
            return False, dash.no_update, dash.no_update

        elif triggered == f"{prefijo}bgbd-btn-confirmar":
            return False, dash.no_update, store_data

        return modal_open, dash.no_update, dash.no_update

    @app.callback(
        Output(f"{prefijo}bgbd-feedback", "children"),
        Output(f"{prefijo}bgbd-loading-output", "children"),
        Output(f"{prefijo}bgbd-store-resultado", "data"),
        Input(f"{prefijo}bgbd-trigger", "data"),
        prevent_initial_call=True
    )
    def ejecutar_guardado(store_data):
        print(f"ejecutar_guardado store_data: {store_data}")
        if not store_data:
            return dash.no_update, dash.no_update, dash.no_update
        try:
            msg = orquestador.guardar(store_data)
            records = orquestador.obtener_todos()
            records = [{**r, "__row_id": i} for i, r in enumerate(records)]
            return html.Span(msg, style={"color": "green"}), "Completado", records
        except Exception as e:
            return html.Span(f"Error: {str(e)}", style={"color": "red"}), \
                f"Error: {str(e)}", dash.no_update