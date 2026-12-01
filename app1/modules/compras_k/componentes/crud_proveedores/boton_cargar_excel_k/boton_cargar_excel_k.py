# modules/compras_k/componentes/boton_cargar_excel_k/boton_cargar_excel_k.py
import base64
import io
import polars as pl
from dash import html, dcc, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import dash


def boton_cargar_excel_k_layout(prefijo=""):
    return html.Div([

        dbc.Button([
            html.I(className="fas fa-upload me-2"), "Cargar Excel"
        ], id=f"{prefijo}bce-btn-cargar", color="primary", size="sm", n_clicks=0),

        dcc.Loading(
            type="circle", fullscreen=True,
            style={"backgroundColor": "rgba(255,255,255,0.7)"},
            children=html.Div(id=f"{prefijo}bce-loading-output")
        ),

        dbc.Modal([
            dbc.ModalHeader("Cargar plantilla de proveedores"),
            dbc.ModalBody([
                dcc.Upload(
                    id=f"{prefijo}bce-upload",
                    multiple=False,
                    children=html.Div([
                        html.I(className="fas fa-file-excel fa-3x mb-3",
                               style={"color": "#198754"}),
                        html.H5("Arrastra o haz clic para seleccionar"),
                        html.P("Solo archivos .xlsx", className="text-muted small")
                    ], className="text-center",
                       style={"height": "140px", "display": "flex",
                              "flexDirection": "column",
                              "justifyContent": "center",
                              "alignItems": "center",
                              "pointerEvents": "none"}),
                    style={
                        "width": "100%", "height": "140px",
                        "borderWidth": "2px", "borderStyle": "dashed",
                        "borderRadius": "10px", "borderColor": "#6c757d",
                        "backgroundColor": "#f8f9fa", "cursor": "pointer"
                    }
                ),
                html.Div(id=f"{prefijo}bce-feedback",
                         style={"marginTop": "8px", "fontSize": "12px"})
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}bce-btn-cancelar",
                           color="secondary", className="me-2"),
                dbc.Button("Ejecutar", id=f"{prefijo}bce-btn-ejecutar",
                           color="success", disabled=True)
            ])
        ], id=f"{prefijo}bce-modal", is_open=False),

        dcc.Store(id=f"{prefijo}bce-store-excel"),
        dcc.Store(id=f"{prefijo}bce-store-resultado"),

    ], style={"display": "inline-block"})


def boton_cargar_excel_k_callbacks(app, prefijo="", orquestador=None):

    @app.callback(
        Output(f"{prefijo}bce-modal", "is_open"),
        Output(f"{prefijo}bce-store-excel", "data"),
        Output(f"{prefijo}bce-btn-ejecutar", "disabled"),
        Output(f"{prefijo}bce-feedback", "children"),
        Output(f"{prefijo}bce-upload", "contents"),
        Output(f"{prefijo}bce-store-resultado", "data"),
        Output(f"{prefijo}bce-loading-output", "children"),
        Input(f"{prefijo}bce-btn-cargar", "n_clicks"),
        Input(f"{prefijo}bce-btn-cancelar", "n_clicks"),
        Input(f"{prefijo}bce-btn-ejecutar", "n_clicks"),
        Input(f"{prefijo}bce-upload", "contents"),
        State(f"{prefijo}bce-upload", "filename"),
        State(f"{prefijo}bce-store-excel", "data"),
        prevent_initial_call=True
    )
    def controlar(n_cargar, n_cancelar, n_ejecutar, contents, filename, excel_data):
        triggered = callback_context.triggered_id

        if triggered == f"{prefijo}bce-btn-cargar":
            return True, None, True, "", None, dash.no_update, dash.no_update

        elif triggered == f"{prefijo}bce-btn-cancelar":
            return False, None, True, "", None, dash.no_update, dash.no_update

        elif triggered == f"{prefijo}bce-upload" and contents:
            return True, contents, False, \
                html.Span(f"{filename} cargado correctamente",
                          style={"color": "green"}), \
                dash.no_update, dash.no_update, dash.no_update

        elif triggered == f"{prefijo}bce-btn-ejecutar":
            if not excel_data:
                return dash.no_update, dash.no_update, dash.no_update, \
                    dash.no_update, dash.no_update, dash.no_update, dash.no_update
            try:
                df = orquestador.ejecutar(excel_data)
                records = df.to_dicts()
                records = [{**r, "__row_id": i} for i, r in enumerate(records)]
                return False, None, True, "", None, records, "Completado"
            except Exception as e:
                return True, dash.no_update, dash.no_update, \
                    html.Span(f"Error: {str(e)}", style={"color": "red"}), \
                    dash.no_update, dash.no_update, f"Error: {str(e)}"

        return dash.no_update, dash.no_update, dash.no_update, \
            dash.no_update, dash.no_update, dash.no_update, dash.no_update