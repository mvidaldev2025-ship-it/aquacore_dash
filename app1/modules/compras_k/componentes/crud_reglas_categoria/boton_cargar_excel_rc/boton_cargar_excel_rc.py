# modules/compras_k/componentes/crud_reglas_categoria/boton_cargar_excel_rc/boton_cargar_excel_rc.py
from dash import html, dcc, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import dash


def boton_cargar_excel_rc_layout(prefijo=""):
    return html.Div([
        dbc.Button([html.I(className="fas fa-upload me-2"), "Cargar Excel"],
                   id=f"{prefijo}bcerc-btn-cargar", color="primary", size="sm", n_clicks=0),

        dcc.Loading(type="circle", fullscreen=True,
                    style={"backgroundColor": "rgba(255,255,255,0.7)"},
                    children=html.Div(id=f"{prefijo}bcerc-loading-output")),

        dbc.Modal([
            dbc.ModalHeader("Cargar reglas de categoria"),
            dbc.ModalBody([
                dcc.Upload(
                    id=f"{prefijo}bcerc-upload", multiple=False,
                    children=html.Div([
                        html.I(className="fas fa-file-excel fa-3x mb-3", style={"color": "#198754"}),
                        html.H5("Arrastra o haz clic para seleccionar"),
                        html.P("Solo archivos .xlsx", className="text-muted small")
                    ], className="text-center",
                       style={"height": "140px", "display": "flex", "flexDirection": "column",
                              "justifyContent": "center", "alignItems": "center", "pointerEvents": "none"}),
                    style={"width": "100%", "height": "140px", "borderWidth": "2px",
                           "borderStyle": "dashed", "borderRadius": "10px",
                           "borderColor": "#6c757d", "backgroundColor": "#f8f9fa", "cursor": "pointer"}
                ),
                html.Div(id=f"{prefijo}bcerc-feedback", style={"marginTop": "8px", "fontSize": "12px"}),
                html.Div(id=f"{prefijo}bcerc-preview-container", style={"marginTop": "12px"})
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}bcerc-btn-cancelar", color="secondary", className="me-2"),
                dbc.Button("Procesar", id=f"{prefijo}bcerc-btn-ejecutar", color="success", disabled=True),
                dbc.Button("Guardar en BD", id=f"{prefijo}bcerc-btn-guardar",
                           color="dark", style={"display": "none"})
            ])
        ], id=f"{prefijo}bcerc-modal", is_open=False, size="lg"),

        dcc.Store(id=f"{prefijo}bcerc-store-excel"),
        dcc.Store(id=f"{prefijo}bcerc-store-preview"),
        dcc.Store(id=f"{prefijo}rc-store-cargar-excel-ok"),
    ], style={"display": "inline-block"})


def boton_cargar_excel_rc_callbacks(app, prefijo="", orquestador=None, orquestador_bd=None):
    """orquestador: OrquestadorCargaReglasRc (lee y limpia el Excel).
    orquestador_bd: OrquestadorReglasCategoriaRc (guarda en BD)."""

    @app.callback(
        Output(f"{prefijo}bcerc-modal", "is_open"),
        Output(f"{prefijo}bcerc-store-excel", "data"),
        Output(f"{prefijo}bcerc-btn-ejecutar", "disabled"),
        Output(f"{prefijo}bcerc-feedback", "children"),
        Output(f"{prefijo}bcerc-upload", "contents"),
        Output(f"{prefijo}bcerc-store-preview", "data"),
        Output(f"{prefijo}bcerc-preview-container", "children"),
        Output(f"{prefijo}bcerc-btn-guardar", "style"),
        Output(f"{prefijo}bcerc-loading-output", "children"),
        Input(f"{prefijo}bcerc-btn-cargar", "n_clicks"),
        Input(f"{prefijo}bcerc-btn-cancelar", "n_clicks"),
        Input(f"{prefijo}bcerc-btn-ejecutar", "n_clicks"),
        Input(f"{prefijo}bcerc-upload", "contents"),
        State(f"{prefijo}bcerc-upload", "filename"),
        State(f"{prefijo}bcerc-store-excel", "data"),
        prevent_initial_call=True
    )
    def controlar(n_cargar, n_cancelar, n_ejecutar, contents, filename, excel_data):
        triggered = callback_context.triggered_id
        oculto = {"display": "none"}

        if triggered == f"{prefijo}bcerc-btn-cargar":
            return True, None, True, "", None, None, "", oculto, dash.no_update

        if triggered == f"{prefijo}bcerc-btn-cancelar":
            return False, None, True, "", None, None, "", oculto, dash.no_update

        if triggered == f"{prefijo}bcerc-upload" and contents:
            return True, contents, False, \
                html.Span(f"{filename} cargado", style={"color": "green"}), \
                dash.no_update, dash.no_update, dash.no_update, oculto, dash.no_update

        if triggered == f"{prefijo}bcerc-btn-ejecutar":
            if not excel_data:
                return dash.no_update, dash.no_update, dash.no_update, dash.no_update, \
                    dash.no_update, dash.no_update, dash.no_update, dash.no_update, dash.no_update
            try:
                df = orquestador.ejecutar(excel_data)
                records = df.to_dicts()
                total = len(records)

                preview = html.Div([
                    html.P(f"{total} reglas detectadas. Se insertaran nuevas y se actualizaran las existentes.",
                           style={"fontSize": "12px", "color": "var(--color-text-tertiary)"})
                ])

                return True, dash.no_update, True, "", None, records, preview, \
                    {"display": "inline-block"}, "Completado"
            except Exception as e:
                return True, dash.no_update, dash.no_update, \
                    html.Span(f"Error: {str(e)}", style={"color": "red"}), \
                    dash.no_update, dash.no_update, dash.no_update, oculto, f"Error: {str(e)}"

        return dash.no_update, dash.no_update, dash.no_update, dash.no_update, \
            dash.no_update, dash.no_update, dash.no_update, dash.no_update, dash.no_update

    @app.callback(
        Output(f"{prefijo}bcerc-modal", "is_open", allow_duplicate=True),
        Output(f"{prefijo}rc-store-cargar-excel-ok", "data"),
        Output(f"{prefijo}bcerc-loading-output", "children", allow_duplicate=True),
        Input(f"{prefijo}bcerc-btn-guardar", "n_clicks"),
        State(f"{prefijo}bcerc-store-preview", "data"),
        prevent_initial_call=True
    )
    def guardar_masivo(n, preview_data):
        if not n or not preview_data:
            raise dash.exceptions.PreventUpdate
        try:
            msg = orquestador_bd.guardar_masivo(preview_data)
            return False, {"msg": msg}, "Completado"
        except Exception as e:
            return dash.no_update, dash.no_update, f"Error: {str(e)}"