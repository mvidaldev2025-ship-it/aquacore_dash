from dash import html, dcc, Input, Output, State, callback_context
import dash_ag_grid as dag
import dash


def grid_k_layout(prefijo="", altura="400px"):
    return html.Div([
        html.Div(id=f"{prefijo}grid-k-titulo"),
        dcc.Loading(
            type="default",
            children=html.Div(
                dag.AgGrid(
                    id=f"{prefijo}grid-k",
                    rowData=[],
                    columnDefs=[],
                    defaultColDef={
                        "filter": True,
                        "floatingFilter": True,
                        "resizable": True,
                        "sortable": True,
                        "editable": True,
                        "minWidth": 120,
                    },
                    dashGridOptions={
                        "animateRows": True,
                        "rowSelection": "multiple",
                        "suppressRowClickSelection": True,
                        "immutableData": True,
                        "getRowId": {"function": "params.data.__row_id"},
                    },
                    style={"height": altura, "width": "100%"},
                    className="ag-theme-alpine",
                ),
                style={"width": "100%", "overflowX": "auto"}
            )
        ),
        dcc.Store(id=f"{prefijo}grid-k-store-editado"),
    ], style={"width": "100%"})


def grid_k_callbacks(app, prefijo="", store_entrada_id="", store_bd_id=""):

    @app.callback(
        Output(f"{prefijo}grid-k", "rowData"),
        Output(f"{prefijo}grid-k", "columnDefs"),
        Output(f"{prefijo}grid-k-store-editado", "data"),
        Input(store_entrada_id, "data"),
        Input(store_bd_id, "data"),
        prevent_initial_call=True
    )
    def actualizar_grid(data_carga, data_bd):
        triggered = callback_context.triggered_id
        data = data_bd if triggered == store_bd_id else data_carga
        if not data:
            return [], [], []
        data = [{**row, "__row_id": row.get("__row_id", i)}
                for i, row in enumerate(data)]
        keys = [k for k in data[0].keys() if k != "__row_id"]
        columnas = [{"headerName": col, "field": col} for col in keys]
        return data, columnas, data

    @app.callback(
        Output(f"{prefijo}grid-k-store-editado", "data", allow_duplicate=True),
        Input(f"{prefijo}grid-k", "rowData"),
        State(f"{prefijo}grid-k-store-editado", "data"),
        prevent_initial_call=True
    )
    def guardar_editado(rowdata, current):
        if rowdata is None or rowdata == current:
            raise dash.exceptions.PreventUpdate
        return rowdata