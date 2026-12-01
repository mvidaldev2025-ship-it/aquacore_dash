# components/boton_guardar_lote_liq.py
from dash import html, dcc, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import dash


def boton_guardar_lote_liq_layout():
    return html.Div([
        dbc.Button([
            html.I(className="fas fa-save me-2"),
            "Guardar Lotes Liq."
        ], id="lote-liq-btn-guardar", color="dark", n_clicks=0, disabled=True),
        dcc.Loading(
            id="lote-liq-loading-guardar",
            type="circle",
            fullscreen=True,
            style={"backgroundColor": "rgba(255,255,255,0.7)"},
            children=html.Div(id="lote-liq-loading-guardar-output")
        ),
        dbc.Modal([
            dbc.ModalHeader([
                html.I(className="fas fa-exclamation-triangle me-2 text-warning"),
                html.H4("Confirmar guardado — Lotes Liquidados")
            ]),
            dbc.ModalBody([
                html.Div(id="lote-liq-guardar-resumen"),
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id="lote-liq-btn-can-guardar",
                           color="secondary", className="me-2"),
                dbc.Button([
                    html.I(className="fas fa-check me-2"),
                    "Confirmar"
                ], id="lote-liq-btn-confirm-guardar", color="success")
            ])
        ], id="lote-liq-modal-guardar", is_open=False, size="lg"),
        html.Div(id="lote-liq-guardar-feedback",
                 style={"marginTop": "8px"}),
        dcc.Store(id="lote-liq-trigger-guardar"),
    ], style={"display": "inline-block"})


def boton_guardar_lote_liq_callbacks(app, orquestador=None):

    @app.callback(
        Output("lote-liq-modal-guardar", "is_open"),
        Output("lote-liq-guardar-resumen", "children"),
        Output("lote-liq-trigger-guardar", "data"),
        Input("lote-liq-btn-guardar", "n_clicks"),
        Input("lote-liq-btn-can-guardar", "n_clicks"),
        Input("lote-liq-btn-confirm-guardar", "n_clicks"),
        State("costos-store-resultado", "data"),  # lee del mismo store
        State("lote-liq-modal-guardar", "is_open"),
        prevent_initial_call=True
    )
    def controlar_modal(n_guardar, n_can, n_confirm, store_data, modal_open):
        triggered = callback_context.triggered_id
        if triggered == "lote-liq-btn-guardar":
            if not store_data:
                return False, "No hay datos cargados.", dash.no_update
            resumen, nuevos, duplicados = orquestador.verificar(store_data)
            return True, resumen, dash.no_update
        elif triggered == "lote-liq-btn-can-guardar":
            return False, dash.no_update, dash.no_update
        elif triggered == "lote-liq-btn-confirm-guardar":
            return False, dash.no_update, store_data
        return modal_open, dash.no_update, dash.no_update

    @app.callback(
        Output("lote-liq-guardar-feedback", "children"),
        Output("lote-liq-loading-guardar-output", "children"),
        Input("lote-liq-trigger-guardar", "data"),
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