# modules/compras_k/componentes/crud_reglas_sector/boton_cargar_excel_rs/boton_cargar_excel_rs.py
from dash import html, dcc, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import dash


def boton_cargar_excel_rs_layout(prefijo=""):
    return html.Div([
        dbc.Button([html.I(className="fas fa-upload me-2"), "Cargar Excel"],
                   id=f"{prefijo}bcers-btn-cargar", color="primary", size="sm", n_clicks=0),

        dcc.Loading(type="circle", fullscreen=True,
                    style={"backgroundColor": "rgba(255,255,255,0.7)"},
                    children=html.Div(id=f"{prefijo}bcers-loading-output")),

        dbc.Modal([
            dbc.ModalHeader("Cargar reglas de sector"),
            dbc.ModalBody([
                dcc.Upload(
                    id=f"{prefijo}bcers-upload", multiple=False,
                    children=html.Div([
                        html.I(className="fas fa-file-excel fa-3x mb-3",
                               style={"color": "#198754"}),
                        html.H5("Arrastra o haz clic para seleccionar"),
                        html.P("Solo archivos .xlsx", className="text-muted small")
                    ], className="text-center",
                       style={"height": "140px", "display": "flex", "flexDirection": "column",
                              "justifyContent": "center", "alignItems": "center",
                              "pointerEvents": "none"}),
                    style={"width": "100%", "height": "140px", "borderWidth": "2px",
                           "borderStyle": "dashed", "borderRadius": "10px",
                           "borderColor": "#6c757d", "backgroundColor": "#f8f9fa",
                           "cursor": "pointer"}
                ),
                html.Div(id=f"{prefijo}bcers-feedback",
                         style={"marginTop": "8px", "fontSize": "12px"}),
                html.Div(id=f"{prefijo}bcers-preview-container",
                         style={"marginTop": "12px"})
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}bcers-btn-cancelar",
                           color="secondary", className="me-2"),
                dbc.Button("Procesar", id=f"{prefijo}bcers-btn-ejecutar",
                           color="success", disabled=True),
                dbc.Button("Guardar en BD", id=f"{prefijo}bcers-btn-guardar",
                           color="dark", style={"display": "none"})
            ])
        ], id=f"{prefijo}bcers-modal", is_open=False, size="lg"),

        dcc.Store(id=f"{prefijo}bcers-store-excel"),
        dcc.Store(id=f"{prefijo}bcers-store-preview"),
        dcc.Store(id=f"{prefijo}rs-store-cargar-excel-ok"),
    ], style={"display": "inline-block"})


def boton_cargar_excel_rs_callbacks(app, prefijo="", orquestador=None, orquestador_bd=None):

    @app.callback(
        Output(f"{prefijo}bcers-modal", "is_open"),
        Output(f"{prefijo}bcers-store-excel", "data"),
        Output(f"{prefijo}bcers-btn-ejecutar", "disabled"),
        Output(f"{prefijo}bcers-feedback", "children"),
        Output(f"{prefijo}bcers-upload", "contents"),
        Output(f"{prefijo}bcers-store-preview", "data"),
        Output(f"{prefijo}bcers-preview-container", "children"),
        Output(f"{prefijo}bcers-btn-guardar", "style"),
        Output(f"{prefijo}bcers-loading-output", "children"),
        Input(f"{prefijo}bcers-btn-cargar", "n_clicks"),
        Input(f"{prefijo}bcers-btn-cancelar", "n_clicks"),
        Input(f"{prefijo}bcers-btn-ejecutar", "n_clicks"),
        Input(f"{prefijo}bcers-upload", "contents"),
        State(f"{prefijo}bcers-upload", "filename"),
        State(f"{prefijo}bcers-store-excel", "data"),
        prevent_initial_call=True
    )
    def controlar(n_cargar, n_cancelar, n_ejecutar, contents, filename, excel_data):
        triggered = callback_context.triggered_id
        oculto = {"display": "none"}

        if triggered == f"{prefijo}bcers-btn-cargar":
            return True, None, True, "", None, None, "", oculto, dash.no_update

        if triggered == f"{prefijo}bcers-btn-cancelar":
            return False, None, True, "", None, None, "", oculto, dash.no_update

        if triggered == f"{prefijo}bcers-upload" and contents:
            return True, contents, False, \
                html.Span(f"{filename} cargado", style={"color": "green"}), \
                dash.no_update, dash.no_update, dash.no_update, oculto, dash.no_update

        if triggered == f"{prefijo}bcers-btn-ejecutar":
            if not excel_data:
                return (dash.no_update,) * 9
            try:
                df = orquestador.ejecutar(excel_data)
                records = df.to_dicts()
                total = len(records)
                preview = html.P(
                    f"{total} reglas detectadas. Se insertarán nuevas y se actualizarán las existentes.",
                    style={"fontSize": "12px", "color": "var(--color-text-tertiary)"}
                )
                return True, dash.no_update, True, "", None, records, preview, \
                    {"display": "inline-block"}, "Completado"
            except Exception as e:
                return True, dash.no_update, dash.no_update, \
                    html.Span(f"Error: {str(e)}", style={"color": "red"}), \
                    dash.no_update, dash.no_update, dash.no_update, oculto, f"Error: {str(e)}"

        return (dash.no_update,) * 9

    @app.callback(
        Output(f"{prefijo}bcers-modal", "is_open", allow_duplicate=True),
        Output(f"{prefijo}rs-store-cargar-excel-ok", "data"),
        Output(f"{prefijo}bcers-loading-output", "children", allow_duplicate=True),
        Input(f"{prefijo}bcers-btn-guardar", "n_clicks"),
        State(f"{prefijo}bcers-store-preview", "data"),
        prevent_initial_call=True
    )
    def guardar_en_bd(n, records):
        if not n or not records:
            return dash.no_update, dash.no_update, dash.no_update
        try:
            msg = orquestador_bd.guardar(records)
            return False, {"ok": True, "msg": msg}, "Completado"
        except Exception as e:
            return dash.no_update, dash.no_update, f"Error: {str(e)}"