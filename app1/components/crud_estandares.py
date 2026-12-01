# components/crud_estandares.py
from dash import html, dcc, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import dash


def crud_estandares_layout(prefijo=""):
    return html.Div([

        # Filtros + botón nuevo
        html.Div([
            html.Div([
                html.Label("Empresa", style={"fontSize": "12px",
                                             "color": "var(--color-text-secondary)",
                                             "marginBottom": "4px"}),
                dcc.Dropdown(id=f"{prefijo}est-empresa",
                             options=[], value=None,
                             placeholder="Selecciona empresa...",
                             style={"minWidth": "200px"})
            ], style={"display": "flex", "flexDirection": "column"}),

            html.Div([
                html.Label("Sector", style={"fontSize": "12px",
                                            "color": "var(--color-text-secondary)",
                                            "marginBottom": "4px"}),
                dcc.Dropdown(id=f"{prefijo}est-sector",
                             options=[], value=None,
                             placeholder="Selecciona sector...",
                             style={"minWidth": "120px"})
            ], style={"display": "flex", "flexDirection": "column"}),

            html.Div([
                html.Label("\u00a0", style={"fontSize": "12px", "marginBottom": "4px"}),
                dbc.Button([html.I(className="fas fa-search me-2"), "Consultar"],
                           id=f"{prefijo}est-btn-consultar",
                           color="primary", n_clicks=0)
            ], style={"display": "flex", "flexDirection": "column"}),

            html.Div([
                html.Label("\u00a0", style={"fontSize": "12px", "marginBottom": "4px"}),
                dbc.Button([html.I(className="fas fa-plus me-2"), "Nuevo"],
                           id=f"{prefijo}est-btn-nuevo",
                           color="success", n_clicks=0)
            ], style={"display": "flex", "flexDirection": "column"}),

        ], style={"display": "flex", "gap": "12px",
                  "flexWrap": "wrap", "alignItems": "flex-end",
                  "marginBottom": "1rem"}),

        # Tabla
        html.Div(id=f"{prefijo}est-tabla-container"),

        # Modal agregar/editar
        dbc.Modal([
            dbc.ModalHeader(html.H5(id=f"{prefijo}est-modal-titulo")),
            dbc.ModalBody([
                dbc.Row([
                    dbc.Col([
                        html.Label("Empresa", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}est-input-empresa",
                                  placeholder="Ej: HENG XIN CIA LTDA", type="text")
                    ], width=12, className="mb-3"),
                    dbc.Col([
                        html.Label("Sector", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}est-input-sector",
                                  placeholder="Ej: H03", type="text")
                    ], width=12, className="mb-3"),
                    dbc.Col([
                        html.Label("Item", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}est-input-item",
                                  placeholder="Ej: FCA", type="text")
                    ], width=12, className="mb-3"),
                    dbc.Col([
                        html.Label("Dirección", style={"fontSize": "12px"}),
                        dcc.Dropdown(
                            id=f"{prefijo}est-input-direccion",
                            options=[
                                {"label": "<=", "value": "<="},
                                {"label": ">=", "value": ">="}
                            ],
                            value=None
                        )
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Valor", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}est-input-valor",
                                  placeholder="Ej: 1.3", type="number")
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Fecha vigencia", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}est-input-fecha",
                                  type="date")
                    ], width=12, className="mb-3"),
                ])
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}est-btn-cancelar",
                           color="secondary", className="me-2"),
                dbc.Button("Guardar", id=f"{prefijo}est-btn-guardar",
                           color="success")
            ])
        ], id=f"{prefijo}est-modal", is_open=False),

        # Modal confirmar borrar
        dbc.Modal([
            dbc.ModalHeader(html.H5("Confirmar eliminación")),
            dbc.ModalBody("¿Está seguro que desea eliminar este estándar?"),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}est-btn-cancelar-borrar",
                           color="secondary", className="me-2"),
                dbc.Button("Eliminar", id=f"{prefijo}est-btn-confirmar-borrar",
                           color="danger")
            ])
        ], id=f"{prefijo}est-modal-borrar", is_open=False),

        # Feedback
        html.Div(id=f"{prefijo}est-feedback", style={"marginTop": "8px"}),

        # Stores
        dcc.Store(id=f"{prefijo}est-store-data"),
        dcc.Store(id=f"{prefijo}est-store-id-seleccionado"),
        dcc.Store(id=f"{prefijo}est-store-modo"),

    ])


def crud_estandares_callbacks(app, prefijo="", orquestador=None):

    # CALLBACK 1 — Poblar empresas
    @app.callback(
        Output(f"{prefijo}est-empresa", "options"),
        Input(f"{prefijo}est-empresa", "id"),
        prevent_initial_call=False
    )
    def poblar_empresas(_):
        if orquestador is None:
            return []
        return orquestador.obtener_empresas()

    # CALLBACK 2 — Poblar sectores
    @app.callback(
        Output(f"{prefijo}est-sector", "options"),
        Output(f"{prefijo}est-sector", "value"),
        Input(f"{prefijo}est-empresa", "value"),
        prevent_initial_call=True
    )
    def poblar_sectores(empresa):
        if not empresa or orquestador is None:
            return [], None
        return orquestador.obtener_sectores(empresa), None

    # CALLBACK 3 — Consultar y construir tabla
    @app.callback(
        Output(f"{prefijo}est-tabla-container", "children"),
        Output(f"{prefijo}est-store-data", "data"),
        Input(f"{prefijo}est-btn-consultar", "n_clicks"),
        Input(f"{prefijo}est-store-modo", "data"),
        State(f"{prefijo}est-empresa", "value"),
        State(f"{prefijo}est-sector", "value"),
        prevent_initial_call=True
    )
    def consultar(n, modo, empresa, sector):
        if not empresa or not sector:
            return html.P("Selecciona empresa y sector.",
                          className="text-muted mt-3"), []
        records = orquestador.consultar(empresa, sector)
        if not records:
            return html.P("No hay estándares registrados.",
                          className="text-muted mt-3"), []

        filas = []
        for r in records:
            filas.append(html.Tr([
                html.Td(r.get("item", ""), style={"padding": "8px 12px",
                        "borderBottom": "0.5px solid var(--color-border-tertiary)"}),
                html.Td(r.get("direccion", ""), style={"textAlign": "center",
                        "padding": "8px 12px",
                        "borderBottom": "0.5px solid var(--color-border-tertiary)"}),
                html.Td(str(r.get("valor", "")), style={"textAlign": "right",
                        "padding": "8px 12px",
                        "borderBottom": "0.5px solid var(--color-border-tertiary)"}),
                html.Td(str(r.get("fecha_vigencia", ""))[:10], style={"textAlign": "right",
                        "padding": "8px 12px",
                        "borderBottom": "0.5px solid var(--color-border-tertiary)"}),
                html.Td([
                    dbc.Button("Editar", id={"type": f"{prefijo}est-btn-editar",
                                             "index": r.get("id")},
                               size="sm", color="link",
                               style={"fontSize": "12px",
                                      "color": "var(--color-text-info)"}),
                    dbc.Button("Borrar", id={"type": f"{prefijo}est-btn-borrar",
                                             "index": r.get("id")},
                               size="sm", color="link",
                               style={"fontSize": "12px",
                                      "color": "var(--color-text-danger)"})
                ], style={"textAlign": "center", "padding": "8px 12px",
                          "borderBottom": "0.5px solid var(--color-border-tertiary)"})
            ]))

        tabla = html.Div(
            html.Table([
                html.Thead(html.Tr([
                    html.Th("Item", style={"padding": "10px 12px",
                            "backgroundColor": "#1a1a2e", "color": "white",
                            "fontWeight": "500", "fontSize": "12px",
                            "textAlign": "left"}),
                    html.Th("Dirección", style={"textAlign": "center",
                            "padding": "10px 12px", "backgroundColor": "#1a1a2e",
                            "color": "white", "fontWeight": "500", "fontSize": "12px"}),
                    html.Th("Estándar", style={"textAlign": "right",
                            "padding": "10px 12px", "backgroundColor": "#1a1a2e",
                            "color": "white", "fontWeight": "500", "fontSize": "12px"}),
                    html.Th("Fecha vigencia", style={"textAlign": "right",
                            "padding": "10px 12px", "backgroundColor": "#1a1a2e",
                            "color": "white", "fontWeight": "500", "fontSize": "12px"}),
                    html.Th("Acciones", style={"textAlign": "center",
                            "padding": "10px 12px", "backgroundColor": "#1a1a2e",
                            "color": "white", "fontWeight": "500", "fontSize": "12px"}),
                ])),
                html.Tbody(filas)
            ], style={"width": "100%", "borderCollapse": "collapse",
                      "fontSize": "13px"}),
            style={"border": "0.5px solid var(--color-border-tertiary)",
                   "borderRadius": "8px", "overflow": "hidden"}
        )
        return tabla, records

    # CALLBACK 4 — Abrir/cerrar modal nuevo
    @app.callback(
        Output(f"{prefijo}est-modal", "is_open"),
        Output(f"{prefijo}est-modal-titulo", "children"),
        Output(f"{prefijo}est-input-empresa", "value"),
        Output(f"{prefijo}est-input-sector", "value"),
        Output(f"{prefijo}est-input-item", "value"),
        Output(f"{prefijo}est-input-direccion", "value"),
        Output(f"{prefijo}est-input-valor", "value"),
        Output(f"{prefijo}est-input-fecha", "value"),
        Output(f"{prefijo}est-store-id-seleccionado", "data"),
        Input(f"{prefijo}est-btn-nuevo", "n_clicks"),
        Input(f"{prefijo}est-btn-cancelar", "n_clicks"),
        Input(f"{prefijo}est-btn-guardar", "n_clicks"),
        Input({"type": f"{prefijo}est-btn-editar", "index": dash.ALL}, "n_clicks"),
        State(f"{prefijo}est-store-data", "data"),
        prevent_initial_call=True
        )
    def controlar_modal(n_nuevo, n_cancelar, n_guardar, n_editar, store_data):
        triggered = callback_context.triggered_id
        
        if triggered == f"{prefijo}est-btn-nuevo":
            return True, "Nuevo estándar", "", "", "", None, None, "", None
        if isinstance(triggered, dict) and triggered.get("type") == f"{prefijo}est-btn-editar":
            if not any(n_editar):
                return dash.no_update, dash.no_update, dash.no_update, dash.no_update, \
                    dash.no_update, dash.no_update, dash.no_update, dash.no_update, dash.no_update
            id_sel = triggered["index"]
            # Buscar el registro en el store
            registro = next((r for r in store_data if r.get("id") == id_sel), None)
            if not registro:
                return dash.no_update, dash.no_update, dash.no_update, dash.no_update, \
                    dash.no_update, dash.no_update, dash.no_update, dash.no_update, dash.no_update
            return (True, "Editar estándar",
                    registro.get("empresa", ""),
                    registro.get("sector", ""),
                    registro.get("item", ""),
                    registro.get("direccion", ""),
                    registro.get("valor", ""),
                    str(registro.get("fecha_vigencia", ""))[:10],
                    id_sel)
        return False, dash.no_update, dash.no_update, dash.no_update, \
            dash.no_update, dash.no_update, dash.no_update, dash.no_update, dash.no_update

    # CALLBACK 5 — Guardar nuevo o editado
    @app.callback(
        Output(f"{prefijo}est-feedback", "children"),
        Output(f"{prefijo}est-store-modo", "data"),
        Input(f"{prefijo}est-btn-guardar", "n_clicks"),
        State(f"{prefijo}est-input-empresa", "value"),
        State(f"{prefijo}est-input-sector", "value"),
        State(f"{prefijo}est-input-item", "value"),
        State(f"{prefijo}est-input-direccion", "value"),
        State(f"{prefijo}est-input-valor", "value"),
        State(f"{prefijo}est-input-fecha", "value"),
        State(f"{prefijo}est-store-id-seleccionado", "data"),
        prevent_initial_call=True
    )
    def guardar(n, empresa, sector, item, direccion, valor, fecha, id_sel):
        if not all([empresa, sector, item, direccion, valor, fecha]):
            return html.Span("Complete todos los campos.",
                             style={"color": "red"}), dash.no_update
        try:
            if id_sel:
                orquestador.actualizar(id_sel, empresa, sector,
                                       item, direccion, float(valor), fecha)
            else:
                orquestador.insertar(empresa, sector, item,
                                     direccion, float(valor), fecha)
            return html.Span("✓ Guardado correctamente.",
                             style={"color": "green"}), {"refresh": True}
        except Exception as e:
            return html.Span(f"Error: {str(e)}", style={"color": "red"}), dash.no_update

    # CALLBACK 6 — Confirmar borrar
    @app.callback(
        Output(f"{prefijo}est-modal-borrar", "is_open"),
        Output(f"{prefijo}est-store-id-seleccionado", "data", allow_duplicate=True),
        Output(f"{prefijo}est-store-modo", "data", allow_duplicate=True),
        Input({"type": f"{prefijo}est-btn-borrar", "index": dash.ALL}, "n_clicks"),
        Input(f"{prefijo}est-btn-cancelar-borrar", "n_clicks"),
        Input(f"{prefijo}est-btn-confirmar-borrar", "n_clicks"),
        State(f"{prefijo}est-store-id-seleccionado", "data"),
        prevent_initial_call=True
        )
    def controlar_modal_borrar(n_borrar, n_cancelar, n_confirmar, id_sel):
        triggered = callback_context.triggered_id
        if isinstance(triggered, dict) and triggered.get("type") == f"{prefijo}est-btn-borrar":
                if not any(n_borrar):
                    return dash.no_update, dash.no_update
                return True, triggered["index"], dash.no_update

        if triggered == f"{prefijo}est-btn-cancelar-borrar":
            return False, dash.no_update, dash.no_update
        if triggered == f"{prefijo}est-btn-confirmar-borrar":
            if id_sel:
                orquestador.eliminar(id_sel)
            return False, None,{"refresh": True}
        return dash.no_update, dash.no_update, dash.no_update