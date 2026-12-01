from dash import html, dcc, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import dash


def boton_guardar_bd_layout(prefijo="", label="Guardar en BD"):
    return html.Div([
        dbc.Button([
            html.I(className="fas fa-save me-2"),
            label
        ], id=f"{prefijo}btn-guardar-bd", color="dark", n_clicks=0),

        dcc.Loading(
            id=f"{prefijo}loading-guardar-bd",
            type="circle",
            fullscreen=True,
            style={"backgroundColor": "rgba(255,255,255,0.7)"},
            children=html.Div(id=f"{prefijo}loading-guardar-bd-output")
        ),

        dbc.Modal([
            dbc.ModalHeader([
                html.I(className="fas fa-exclamation-triangle me-2 text-warning"),
                html.H4("Confirmar guardado")
            ]),
            dbc.ModalBody([
                html.Div(id=f"{prefijo}guardar-bd-resumen"),
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}btn-can-guardar-bd",
                           color="secondary", className="me-2"),
                dbc.Button([
                    html.I(className="fas fa-check me-2"),
                    "Confirmar"
                ], id=f"{prefijo}btn-confirm-guardar-bd", color="success")
            ])
        ], id=f"{prefijo}modal-guardar-bd", is_open=False, size="lg"),

        html.Div(id=f"{prefijo}guardar-bd-feedback",
                 style={"marginTop": "8px"}),

        dcc.Store(id=f"{prefijo}trigger-guardar-bd"),

    ], style={"display": "inline-block"})


def boton_guardar_bd_callbacks(app, prefijo="", orquestador=None):

    # CALLBACK 1 — Controlar modal
    @app.callback(
        Output(f"{prefijo}modal-guardar-bd", "is_open"),
        Output(f"{prefijo}guardar-bd-resumen", "children"),
        Output(f"{prefijo}trigger-guardar-bd", "data"),
        Input(f"{prefijo}btn-guardar-bd", "n_clicks"),
        Input(f"{prefijo}btn-can-guardar-bd", "n_clicks"),
        Input(f"{prefijo}btn-confirm-guardar-bd", "n_clicks"),
        State(f"{prefijo}store-resultado", "data"),
        State(f"{prefijo}modal-guardar-bd", "is_open"),
        prevent_initial_call=True
    )
    def controlar_modal(n_guardar, n_can, n_confirm, store_data, modal_open):
        triggered = callback_context.triggered_id

        if triggered == f"{prefijo}btn-guardar-bd":
            if not store_data:
                return False, "No hay datos cargados.", dash.no_update
            resumen, nuevos, duplicados = orquestador.verificar(store_data)
            return True, resumen, dash.no_update

        elif triggered == f"{prefijo}btn-can-guardar-bd":
            return False, dash.no_update, dash.no_update

        elif triggered == f"{prefijo}btn-confirm-guardar-bd":
            return False, dash.no_update, store_data

        return modal_open, dash.no_update, dash.no_update

    # CALLBACK 2 — Ejecutar guardado
    @app.callback(
        Output(f"{prefijo}guardar-bd-feedback", "children"),
        Output(f"{prefijo}loading-guardar-bd-output", "children"),
        Input(f"{prefijo}trigger-guardar-bd", "data"),
        prevent_initial_call=True
    )
    def ejecutar_guardado(store_data):
        if not store_data:
            return dash.no_update, dash.no_update
        try:
            msg = orquestador.guardar(store_data)
            return html.Span(msg, style={"color": "green"}), "✓ Completado"
        except Exception as e:
            return html.Span(f"Error: {str(e)}", style={"color": "red"}), f"Error: {str(e)}"