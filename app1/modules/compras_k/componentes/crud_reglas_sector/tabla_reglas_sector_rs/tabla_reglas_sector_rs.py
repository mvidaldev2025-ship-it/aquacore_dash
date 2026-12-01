# modules/compras_k/componentes/crud_reglas_sector/tabla_reglas_sector_rs/tabla_reglas_sector_rs.py
from dash import html, dcc, Input, Output, State
import dash_ag_grid as dag
import dash_bootstrap_components as dbc
import dash


def tabla_reglas_sector_rs_layout(prefijo=""):
    return html.Div([
        html.Div([
            dbc.Button([html.I(className="fas fa-edit me-2"), "Editar seleccion"],
                       id=f"{prefijo}trs-btn-editar-sel", color="primary", size="sm",
                       outline=True, disabled=True, className="me-2"),
            dbc.Button([html.I(className="fas fa-trash me-2"), "Eliminar seleccion"],
                       id=f"{prefijo}trs-btn-eliminar-sel", color="danger", size="sm",
                       outline=True, disabled=True),
            html.Span(id=f"{prefijo}trs-feedback-eliminar",
                      style={"fontSize": "12px", "marginLeft": "12px"}),
        ], style={"marginBottom": "10px"}),

        dcc.Loading(
            type="default",
            children=dag.AgGrid(
                id=f"{prefijo}trs-grid",
                rowData=[],
                columnDefs=[
                    {"headerName": "Empresa", "field": "empresa", "minWidth": 160},
                    {"headerName": "Bodega",  "field": "bodega",  "minWidth": 120},
                    {"headerName": "Sector",  "field": "sector",  "minWidth": 120},
                    {"headerName": "Activo",  "field": "activo",  "maxWidth": 90},
                ],
                defaultColDef={
                    "filter": True, "floatingFilter": True,
                    "resizable": True, "sortable": True, "minWidth": 100,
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

        dcc.Store(id=f"{prefijo}trs-store-data"),
        dcc.Store(id=f"{prefijo}trs-store-fila-seleccionada"),
    ])


def tabla_reglas_sector_rs_callbacks(app, prefijo="", orquestador=None, refresh_inputs=None):
    inputs_extra = [Input(cid, prop) for cid, prop in (refresh_inputs or [])]

    # Callback 1 — cargar datos al grid
    @app.callback(
        Output(f"{prefijo}trs-grid", "rowData"),
        Output(f"{prefijo}trs-store-data", "data"),
        *inputs_extra,
        prevent_initial_call=False
    )
    def cargar_grid(*args):
        records = orquestador.obtener_todos()
        return records, records

    # Callback 2 — habilitar botones segun seleccion
    @app.callback(
        Output(f"{prefijo}trs-btn-editar-sel", "disabled"),
        Output(f"{prefijo}trs-btn-eliminar-sel", "disabled"),
        Output(f"{prefijo}trs-store-fila-seleccionada", "data"),
        Input(f"{prefijo}trs-grid", "selectedRows"),
        prevent_initial_call=True
    )
    def actualizar_seleccion(filas_sel):
        if not filas_sel:
            return True, True, None
        return False, False, filas_sel[0]

    # Callback 3 — eliminar
    @app.callback(
        Output(f"{prefijo}trs-feedback-eliminar", "children"),
        Input(f"{prefijo}trs-btn-eliminar-sel", "n_clicks"),
        State(f"{prefijo}trs-store-fila-seleccionada", "data"),
        prevent_initial_call=True
    )
    def eliminar(n, fila):
        if not n or not fila:
            raise dash.exceptions.PreventUpdate
        msg = orquestador.borrar(fila["id"])
        return html.Span(msg[1], style={"color": "green" if msg[0] else "red"})