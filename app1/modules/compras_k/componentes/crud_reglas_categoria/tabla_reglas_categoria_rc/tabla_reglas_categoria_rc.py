# modules/compras_k/componentes/crud_reglas_categoria/tabla_reglas_categoria_rc/tabla_reglas_categoria_rc.py
from dash import html, dcc, Input, Output, State, callback_context
import dash_ag_grid as dag
import dash_bootstrap_components as dbc
import dash


def tabla_reglas_categoria_rc_layout(prefijo=""):
    return html.Div([
        html.Div([
            dbc.Button([html.I(className="fas fa-edit me-2"), "Editar seleccion"],
                       id=f"{prefijo}trc-btn-editar-sel", color="primary", size="sm",
                       outline=True, disabled=True, className="me-2"),
            dbc.Button([html.I(className="fas fa-trash me-2"), "Eliminar seleccion"],
                       id=f"{prefijo}trc-btn-eliminar-sel", color="danger", size="sm",
                       outline=True, disabled=True),
        ], style={"marginBottom": "10px"}),

        dcc.Loading(
            type="default",
            children=dag.AgGrid(
                id=f"{prefijo}trc-grid",
                rowData=[],
                columnDefs=[
                    {"headerName": "Empresa", "field": "empresa"},
                    {"headerName": "Categoria", "field": "categoria"},
                    {"headerName": "Transaccion", "field": "transaccion"},
                    {"headerName": "Producto", "field": "producto", "minWidth": 220},
                    {"headerName": "Cat. compras", "field": "categoria_compras"},
                    {"headerName": "Cat. reporte", "field": "categoria_reporte"},
                    {"headerName": "Activo", "field": "activo", "maxWidth": 90},
                    {"headerName": "Tipo Empresa", "field": "tipo_empresa", "minWidth": 140},
                ],
                defaultColDef={
                    "filter": True, "floatingFilter": True,
                    "resizable": True, "sortable": True, "minWidth": 120,
                },
                dashGridOptions={
                    "pagination": True,
                    "paginationPageSize": 50,
                    "rowSelection": "single",
                    "animateRows": True,
                },
                style={"height": "550px", "width": "100%"},
                className="ag-theme-alpine",
            ),
        ),

        dcc.Store(id=f"{prefijo}trc-store-data"),
        dcc.Store(id=f"{prefijo}trc-store-fila-seleccionada"),
    ])


def tabla_reglas_categoria_rc_callbacks(app, prefijo="", orquestador=None, refresh_inputs=None):
    inputs_extra = [Input(cid, prop) for cid, prop in (refresh_inputs or [])]

    # Callback 1 — cargar datos al grid
    @app.callback(
        Output(f"{prefijo}trc-grid", "rowData"),
        Output(f"{prefijo}trc-store-data", "data"),
        *inputs_extra,
        prevent_initial_call=False
    )
    def cargar_grid(*args):
        records = orquestador.obtener_todos()
        return records, records

    # Callback 2 — habilitar botones segun seleccion
    @app.callback(
        Output(f"{prefijo}trc-btn-editar-sel", "disabled"),
        Output(f"{prefijo}trc-btn-eliminar-sel", "disabled"),
        Output(f"{prefijo}trc-store-fila-seleccionada", "data"),
        Input(f"{prefijo}trc-grid", "selectedRows"),
        prevent_initial_call=True
    )
    def actualizar_seleccion(filas_sel):
        if not filas_sel:
            return True, True, None
        return False, False, filas_sel[0]

    # Callback 3 — eliminar
    @app.callback(
        Output(f"{prefijo}trc-feedback-eliminar", "children"),
        Input(f"{prefijo}trc-btn-eliminar-sel", "n_clicks"),
        State(f"{prefijo}trc-store-fila-seleccionada", "data"),
        prevent_initial_call=True
    )
    def eliminar(n, fila):
        if not n or not fila:
            raise dash.exceptions.PreventUpdate
        msg = orquestador.eliminar([fila["id"]])
        return html.Span(msg, style={"color": "green"})