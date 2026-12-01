# components/finanzas/crud_empresas_bot.py
from dash import html, dcc, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import dash


def crud_empresas_bot_layout(prefijo=""):
    return html.Div([

        # Header + botón nuevo
        html.Div([
            html.Div([
                html.P("Lista de empresas disponibles para el bot de descarga.",
                       style={"fontSize": "11px", "color": "var(--color-text-tertiary)",
                              "margin": "0"})
            ]),
            dbc.Button([html.I(className="fas fa-plus me-2"), "Nuevo"],
                       id=f"{prefijo}eb-btn-nuevo",
                       color="success", n_clicks=0)
        ], style={"display": "flex", "alignItems": "center",
                  "justifyContent": "space-between", "marginBottom": "1rem"}),

        # Tabla
        html.Div(id=f"{prefijo}eb-tabla-container"),

        # Modal agregar/editar
        dbc.Modal([
            dbc.ModalHeader(html.H5(id=f"{prefijo}eb-modal-titulo")),
            dbc.ModalBody([
                dbc.Row([
                    dbc.Col([
                        html.Label("Nombre empresa (exacto como aparece en Acosux)",
                                   style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}eb-input-nombre",
                                  placeholder="Ej: HENG XIN CIA LTDA (HX04)",
                                  type="text")
                    ], width=12, className="mb-3"),
                ])
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}eb-btn-cancelar",
                           color="secondary", className="me-2"),
                dbc.Button("Guardar", id=f"{prefijo}eb-btn-guardar",
                           color="success")
            ])
        ], id=f"{prefijo}eb-modal", is_open=False),

        # Modal confirmar borrar
        dbc.Modal([
            dbc.ModalHeader(html.H5("Confirmar eliminación")),
            dbc.ModalBody("¿Está seguro que desea eliminar esta empresa?"),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}eb-btn-cancelar-borrar",
                           color="secondary", className="me-2"),
                dbc.Button("Eliminar", id=f"{prefijo}eb-btn-confirmar-borrar",
                           color="danger")
            ])
        ], id=f"{prefijo}eb-modal-borrar", is_open=False),

        # Feedback
        dbc.Alert(id=f"{prefijo}eb-feedback",
                  is_open=False, duration=4000,
                  style={"marginTop": "8px", "fontSize": "13px"}),

        # Stores
        dcc.Store(id=f"{prefijo}eb-store-data"),
        dcc.Store(id=f"{prefijo}eb-store-id-seleccionado"),
        dcc.Store(id=f"{prefijo}eb-store-modo"),
    ])


def crud_empresas_bot_callbacks(app, prefijo="", orquestador=None):

    # CALLBACK 1 — Cargar tabla
    @app.callback(
        Output(f"{prefijo}eb-tabla-container", "children"),
        Output(f"{prefijo}eb-store-data", "data"),
        Input(f"{prefijo}eb-store-modo", "data"),
        prevent_initial_call=False
    )
    def cargar_tabla(modo):
        records = orquestador.obtener_tabla() if orquestador else []
        if not records:
            return html.P("No hay empresas registradas.",
                          className="text-muted mt-3"), []

        th_style = {"padding": "9px 10px", "backgroundColor": "#1a1a2e",
                    "color": "white", "fontWeight": "500", "fontSize": "11px"}
        td_style = {"padding": "8px 10px", "fontSize": "12px",
                    "borderBottom": "0.5px solid var(--color-border-tertiary)"}

        filas = []
        for r in records:
            filas.append(html.Tr([
                html.Td(r.get("id", ""), style={**td_style,
                        "color": "var(--color-text-tertiary)",
                        "width": "50px"}),
                html.Td(r.get("nombre", ""), style=td_style),
                html.Td([
                    dbc.Button("Editar",
                               id={"type": f"{prefijo}eb-btn-editar",
                                   "index": r.get("id")},
                               size="sm", color="link",
                               style={"fontSize": "12px",
                                      "color": "var(--color-text-info)"}),
                    dbc.Button("Borrar",
                               id={"type": f"{prefijo}eb-btn-borrar",
                                   "index": r.get("id")},
                               size="sm", color="link",
                               style={"fontSize": "12px",
                                      "color": "var(--color-text-danger)"})
                ], style={**td_style, "textAlign": "center"})
            ]))

        tabla = html.Div(
            html.Table([
                html.Thead(html.Tr([
                    html.Th("ID", style={**th_style, "width": "50px"}),
                    html.Th("Nombre empresa", style=th_style),
                    html.Th("Acciones", style={**th_style, "textAlign": "center"})
                ])),
                html.Tbody(filas)
            ], style={"width": "100%", "borderCollapse": "collapse"}),
            style={"border": "0.5px solid var(--color-border-tertiary)",
                   "borderRadius": "8px", "overflowX": "auto"}
        )
        return tabla, records

    # CALLBACK 2 — Controlar modal nuevo/editar
    @app.callback(
        Output(f"{prefijo}eb-modal", "is_open"),
        Output(f"{prefijo}eb-modal-titulo", "children"),
        Output(f"{prefijo}eb-input-nombre", "value"),
        Output(f"{prefijo}eb-store-id-seleccionado", "data"),
        Input(f"{prefijo}eb-btn-nuevo", "n_clicks"),
        Input(f"{prefijo}eb-btn-cancelar", "n_clicks"),
        Input(f"{prefijo}eb-btn-guardar", "n_clicks"),
        Input({"type": f"{prefijo}eb-btn-editar", "index": dash.ALL}, "n_clicks"),
        State(f"{prefijo}eb-store-data", "data"),
        prevent_initial_call=True
    )
    def controlar_modal(n_nuevo, n_cancelar, n_guardar, n_editar, store_data):
        triggered = callback_context.triggered_id
        cerrado = (False, dash.no_update, dash.no_update, dash.no_update)

        if triggered == f"{prefijo}eb-btn-nuevo":
            return True, "Nueva empresa", "", None

        if isinstance(triggered, dict) and triggered.get("type") == f"{prefijo}eb-btn-editar":
            if not any(n_editar):
                return cerrado
            id_sel = triggered["index"]
            r = next((x for x in (store_data or []) if x.get("id") == id_sel), None)
            if not r:
                return cerrado
            return True, "Editar empresa", r.get("nombre", ""), id_sel

        return cerrado

    # CALLBACK 3 — Guardar
    @app.callback(
        Output(f"{prefijo}eb-feedback", "children"),
        Output(f"{prefijo}eb-feedback", "is_open"),
        Output(f"{prefijo}eb-feedback", "color"),
        Output(f"{prefijo}eb-store-modo", "data"),
        Input(f"{prefijo}eb-btn-guardar", "n_clicks"),
        State(f"{prefijo}eb-input-nombre", "value"),
        State(f"{prefijo}eb-store-id-seleccionado", "data"),
        prevent_initial_call=True
    )
    def guardar(n, nombre, id_sel):
        if not n:
            return dash.no_update, False, dash.no_update, dash.no_update
        if not nombre or nombre.strip() == "":
            return "El nombre es obligatorio.", True, "danger", dash.no_update
        try:
            datos = {"nombre": nombre.strip()}
            ok, msg = orquestador.guardar(datos, id_sel)
            color = "success" if ok else "danger"
            return msg, True, color, {"refresh": True} if ok else dash.no_update
        except Exception as e:
            return f"Error: {str(e)}", True, "danger", dash.no_update

    # CALLBACK 4 — Controlar modal borrar
    @app.callback(
        Output(f"{prefijo}eb-modal-borrar", "is_open"),
        Output(f"{prefijo}eb-store-id-seleccionado", "data", allow_duplicate=True),
        Output(f"{prefijo}eb-store-modo", "data", allow_duplicate=True),
        Input({"type": f"{prefijo}eb-btn-borrar", "index": dash.ALL}, "n_clicks"),
        Input(f"{prefijo}eb-btn-cancelar-borrar", "n_clicks"),
        Input(f"{prefijo}eb-btn-confirmar-borrar", "n_clicks"),
        State(f"{prefijo}eb-store-id-seleccionado", "data"),
        prevent_initial_call=True
    )
    def controlar_modal_borrar(n_borrar, n_cancelar, n_confirmar, id_sel):
        triggered = callback_context.triggered_id
        if isinstance(triggered, dict) and triggered.get("type") == f"{prefijo}eb-btn-borrar":
            if not any(n_borrar):
                return dash.no_update, dash.no_update, dash.no_update
            return True, triggered["index"], dash.no_update
        if triggered == f"{prefijo}eb-btn-cancelar-borrar":
            return False, dash.no_update, dash.no_update
        if triggered == f"{prefijo}eb-btn-confirmar-borrar":
            if id_sel:
                orquestador.borrar(id_sel)
            return False, None, {"refresh": True}
        return dash.no_update, dash.no_update, dash.no_update