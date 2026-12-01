# components/crud_precio_balanceado.py
from datetime import date
from dash import html, dcc, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import dash


def crud_precio_balanceado_layout(prefijo=""):
    return html.Div([

        # Header + botón nuevo
        html.Div([
            html.P("El registro más reciente es el vigente para los cálculos.",
                   style={"fontSize": "11px", "color": "var(--color-text-tertiary)",
                          "margin": "0"}),
            dbc.Button([html.I(className="fas fa-plus me-2"), "Nuevo"],
                       id=f"{prefijo}pb-btn-nuevo",
                       color="success", n_clicks=0)
        ], style={"display": "flex", "alignItems": "center",
                  "justifyContent": "space-between", "marginBottom": "1rem"}),

        # Tabla
        html.Div(id=f"{prefijo}pb-tabla-container"),

        # Modal agregar/editar
        dbc.Modal([
            dbc.ModalHeader(html.H5(id=f"{prefijo}pb-modal-titulo")),
            dbc.ModalBody([
                dbc.Row([
                    dbc.Col([
                        html.Label("Proveedor", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}pb-input-proveedor",
                                  placeholder="Ej: Pronaca", type="text")
                    ], width=12, className="mb-3"),
                    dbc.Col([
                        html.Label("RUC", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}pb-input-ruc",
                                  placeholder="Opcional", type="text")
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Fecha", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}pb-input-fecha", type="date")
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Precio $/lb", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}pb-input-precio",
                                  placeholder="Ej: 0.45", type="number", step=0.01)
                    ], width=6, className="mb-3"),
                ])
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}pb-btn-cancelar",
                           color="secondary", className="me-2"),
                dbc.Button("Guardar", id=f"{prefijo}pb-btn-guardar",
                           color="success")
            ])
        ], id=f"{prefijo}pb-modal", is_open=False),

        # Modal confirmar borrar
        dbc.Modal([
            dbc.ModalHeader(html.H5("Confirmar eliminación")),
            dbc.ModalBody("¿Está seguro que desea eliminar este precio?"),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}pb-btn-cancelar-borrar",
                           color="secondary", className="me-2"),
                dbc.Button("Eliminar", id=f"{prefijo}pb-btn-confirmar-borrar",
                           color="danger")
            ])
        ], id=f"{prefijo}pb-modal-borrar", is_open=False),

        # Feedback
        dbc.Alert(id=f"{prefijo}pb-feedback",
                  is_open=False, duration=4000,
                  style={"marginTop": "8px", "fontSize": "13px"}),

        # Stores
        dcc.Store(id=f"{prefijo}pb-store-data"),
        dcc.Store(id=f"{prefijo}pb-store-id-seleccionado"),
        dcc.Store(id=f"{prefijo}pb-store-modo"),
    ])


def crud_precio_balanceado_callbacks(app, prefijo="", orquestador=None):

    # CALLBACK 1 — Cargar tabla
    @app.callback(
        Output(f"{prefijo}pb-tabla-container", "children"),
        Output(f"{prefijo}pb-store-data", "data"),
        Input(f"{prefijo}pb-store-modo", "data"),
        prevent_initial_call=False
    )
    def cargar_tabla(modo):
        records = orquestador.obtener_tabla() if orquestador else []
        if not records:
            return html.P("No hay precios de balanceado registrados.",
                          className="text-muted mt-3"), []

        th_style = {"padding": "9px 10px", "backgroundColor": "#1a1a2e",
                    "color": "white", "fontWeight": "500", "fontSize": "11px"}
        td_style = {"padding": "8px 10px", "fontSize": "12px",
                    "borderBottom": "0.5px solid var(--color-border-tertiary)"}

        vigentes = {}
        for r in records:
            prov = r.get("proveedor")
            if prov not in vigentes:
                vigentes[prov] = r.get("id")

        filas = []
        for r in records:
            es_vigente = vigentes.get(r.get("proveedor")) == r.get("id")
            filas.append(html.Tr([
                html.Td([
                    r.get("proveedor", ""),
                    dbc.Badge("vigente", color="success",
                              className="ms-2", style={"fontSize": "10px"})
                    if es_vigente else ""
                ], style=td_style),
                html.Td(r.get("ruc", ""), style={
                    **td_style,
                    "color": "var(--color-text-tertiary)" if not es_vigente else "inherit"
                }),
                html.Td(str(r.get("fecha", ""))[:10], style={
                    **td_style, "textAlign": "center",
                    "color": "var(--color-text-tertiary)" if not es_vigente else "inherit"
                }),
                html.Td(f"$ {r.get('precio_lb', '')}", style={
                    **td_style, "textAlign": "right",
                    "color": "var(--color-text-tertiary)" if not es_vigente else "inherit"
                }),
                html.Td([
                    dbc.Button("Editar",
                               id={"type": f"{prefijo}pb-btn-editar", "index": r.get("id")},
                               size="sm", color="link",
                               style={"fontSize": "12px", "color": "var(--color-text-info)"}),
                    dbc.Button("Borrar",
                               id={"type": f"{prefijo}pb-btn-borrar", "index": r.get("id")},
                               size="sm", color="link",
                               style={"fontSize": "12px", "color": "var(--color-text-danger)"})
                ], style={**td_style, "textAlign": "center"})
            ]))

        tabla = html.Div(
            html.Table([
                html.Thead(html.Tr([
                    html.Th("Proveedor", style=th_style),
                    html.Th("RUC", style=th_style),
                    html.Th("Fecha", style={**th_style, "textAlign": "center"}),
                    html.Th("Precio $/lb", style={**th_style, "textAlign": "right"}),
                    html.Th("Acciones", style={**th_style, "textAlign": "center"}),
                ])),
                html.Tbody(filas)
            ], style={"width": "100%", "borderCollapse": "collapse"}),
            style={"border": "0.5px solid var(--color-border-tertiary)",
                   "borderRadius": "8px", "overflowX": "auto"}
        )
        return tabla, records

    # CALLBACK 2 — Controlar modal nuevo/editar
    @app.callback(
        Output(f"{prefijo}pb-modal", "is_open"),
        Output(f"{prefijo}pb-modal-titulo", "children"),
        Output(f"{prefijo}pb-input-proveedor", "value"),
        Output(f"{prefijo}pb-input-ruc", "value"),
        Output(f"{prefijo}pb-input-fecha", "value"),
        Output(f"{prefijo}pb-input-precio", "value"),
        Output(f"{prefijo}pb-store-id-seleccionado", "data"),
        Input(f"{prefijo}pb-btn-nuevo", "n_clicks"),
        Input(f"{prefijo}pb-btn-cancelar", "n_clicks"),
        Input(f"{prefijo}pb-btn-guardar", "n_clicks"),
        Input({"type": f"{prefijo}pb-btn-editar", "index": dash.ALL}, "n_clicks"),
        State(f"{prefijo}pb-store-data", "data"),
        prevent_initial_call=True
    )
    def controlar_modal(n_nuevo, n_cancelar, n_guardar, n_editar, store_data):
        triggered = callback_context.triggered_id
        cerrado = (False, dash.no_update, dash.no_update, dash.no_update,
                   dash.no_update, dash.no_update, dash.no_update)

        if triggered == f"{prefijo}pb-btn-nuevo":
            return True, "Nuevo precio balanceado", "", "", None, None, None

        if isinstance(triggered, dict) and triggered.get("type") == f"{prefijo}pb-btn-editar":
            if not any(n_editar):
                return cerrado
            id_sel = triggered["index"]
            r = next((x for x in (store_data or []) if x.get("id") == id_sel), None)
            if not r:
                return cerrado
            return (True, "Editar precio balanceado",
                    r.get("proveedor", ""),
                    r.get("ruc", ""),
                    str(r.get("fecha", ""))[:10],
                    r.get("precio_lb"),
                    id_sel)

        return cerrado

    # CALLBACK 3 — Guardar
    @app.callback(
        Output(f"{prefijo}pb-feedback", "children"),
        Output(f"{prefijo}pb-feedback", "is_open"),
        Output(f"{prefijo}pb-feedback", "color"),
        Output(f"{prefijo}pb-store-modo", "data"),
        Input(f"{prefijo}pb-btn-guardar", "n_clicks"),
        State(f"{prefijo}pb-input-proveedor", "value"),
        State(f"{prefijo}pb-input-ruc", "value"),
        State(f"{prefijo}pb-input-fecha", "value"),
        State(f"{prefijo}pb-input-precio", "value"),
        State(f"{prefijo}pb-store-id-seleccionado", "data"),
        prevent_initial_call=True
    )
    def guardar(n, proveedor, ruc, fecha, precio, id_sel):
        if not n:
            return dash.no_update, False, dash.no_update, dash.no_update
        if any(v is None or v == "" for v in [proveedor, fecha, precio]):
            return "Complete proveedor, fecha y precio.", True, "danger", dash.no_update
        try:
            datos = {
                "proveedor": proveedor,
                "ruc": ruc or "",
                "fecha": date.fromisoformat(fecha),
                "precio_lb": float(precio)
            }
            ok, msg = orquestador.guardar(datos, id_sel)
            color = "success" if ok else "danger"
            return msg, True, color, {"refresh": True} if ok else dash.no_update
        except Exception as e:
            return f"Error: {str(e)}", True, "danger", dash.no_update

    # CALLBACK 4 — Controlar modal borrar
    @app.callback(
        Output(f"{prefijo}pb-modal-borrar", "is_open"),
        Output(f"{prefijo}pb-store-id-seleccionado", "data", allow_duplicate=True),
        Output(f"{prefijo}pb-store-modo", "data", allow_duplicate=True),
        Input({"type": f"{prefijo}pb-btn-borrar", "index": dash.ALL}, "n_clicks"),
        Input(f"{prefijo}pb-btn-cancelar-borrar", "n_clicks"),
        Input(f"{prefijo}pb-btn-confirmar-borrar", "n_clicks"),
        State(f"{prefijo}pb-store-id-seleccionado", "data"),
        prevent_initial_call=True
    )
    def controlar_modal_borrar(n_borrar, n_cancelar, n_confirmar, id_sel):
        triggered = callback_context.triggered_id
        if isinstance(triggered, dict) and triggered.get("type") == f"{prefijo}pb-btn-borrar":
            if not any(n_borrar):
                return dash.no_update, dash.no_update, dash.no_update
            return True, triggered["index"], dash.no_update
        if triggered == f"{prefijo}pb-btn-cancelar-borrar":
            return False, dash.no_update, dash.no_update
        if triggered == f"{prefijo}pb-btn-confirmar-borrar":
            if id_sel:
                orquestador.borrar(id_sel)
            return False, None, {"refresh": True}
        return dash.no_update, dash.no_update, dash.no_update