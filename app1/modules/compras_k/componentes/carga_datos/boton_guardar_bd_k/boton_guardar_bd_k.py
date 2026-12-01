# modules/compras_k/componentes/carga_datos/boton_guardar_bd_k/boton_guardar_bd_k.py
from dash import html, dcc, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import dash


def boton_guardar_bd_k_layout(prefijo=""):
    return html.Div([

        dbc.Button([
            html.I(className="fas fa-save me-2"),
            "Guardar en BD"
        ], id=f"{prefijo}btn-guardar-bd-k", color="warning", n_clicks=0),

        dcc.Loading(
            id=f"{prefijo}loading-guardar-bd-k",
            type="circle",
            fullscreen=True,
            style={"backgroundColor": "rgba(255,255,255,0.7)"},
            children=html.Div(id=f"{prefijo}loading-guardar-bd-k-output")
        ),

        dbc.Modal([
            dbc.ModalHeader(html.H5("Confirmar guardado")),
            dbc.ModalBody([
                html.Div(id=f"{prefijo}guardar-bd-k-resumen"),
                html.P("Los registros existentes del mismo periodo seran reemplazados.",
                       style={"fontSize": "12px",
                              "color": "var(--color-text-tertiary)",
                              "marginTop": "8px"})
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}btn-can-guardar-bd-k",
                           color="secondary", className="me-2"),
                dbc.Button("Confirmar", id=f"{prefijo}btn-confirm-guardar-bd-k",
                           color="warning")
            ])
        ], id=f"{prefijo}modal-guardar-bd-k", is_open=False),

        html.Div(id=f"{prefijo}guardar-bd-k-feedback",
                 style={"fontSize": "13px", "marginTop": "6px"}),

        dcc.Store(id=f"{prefijo}trigger-guardar-bd-k"),

    ], style={"display": "inline-block"})


def boton_guardar_bd_k_callbacks(app, prefijo="", orquestador=None):

    @app.callback(
        Output(f"{prefijo}modal-guardar-bd-k", "is_open"),
        Output(f"{prefijo}guardar-bd-k-resumen", "children"),
        Output(f"{prefijo}trigger-guardar-bd-k", "data"),
        Input(f"{prefijo}btn-guardar-bd-k", "n_clicks"),
        Input(f"{prefijo}btn-can-guardar-bd-k", "n_clicks"),
        Input(f"{prefijo}btn-confirm-guardar-bd-k", "n_clicks"),
        State(f"{prefijo}store-completo-k", "data"),
        prevent_initial_call=True
    )
    def controlar_modal(n_guardar, n_can, n_confirm, store_data):
        triggered = callback_context.triggered_id

        if triggered == f"{prefijo}btn-guardar-bd-k":
            if not store_data:
                return False, "No hay datos cargados.", dash.no_update
            total = len(store_data)
            resumen = html.Span(f"{total} registros listos para guardar.")
            return True, resumen, dash.no_update

        elif triggered == f"{prefijo}btn-can-guardar-bd-k":
            return False, dash.no_update, dash.no_update

        elif triggered == f"{prefijo}btn-confirm-guardar-bd-k":
            return False, dash.no_update, store_data

        return dash.no_update, dash.no_update, dash.no_update

    @app.callback(
        Output(f"{prefijo}guardar-bd-k-feedback", "children"),
        Output(f"{prefijo}loading-guardar-bd-k-output", "children"),
        Input(f"{prefijo}trigger-guardar-bd-k", "data"),
        prevent_initial_call=True
    )
    def ejecutar_guardado(store_data):
        if not store_data:
            return dash.no_update, dash.no_update
        try:
            msg = orquestador.guardar(store_data)
            return html.Span(msg, style={"color": "green"}), "Completado"
        except Exception as e:
            return html.Span(f"Error: {str(e)}", style={"color": "red"}), f"Error: {str(e)}"