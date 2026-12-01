from dash import html, dcc, Input, Output, State
import dash_ag_grid as dag
import dash


def grid_k_layout(prefijo="", store_entrada_id=""):
    return html.Div([
        dcc.Loading(
            type="default",
            children=dag.AgGrid(
                id=f"{prefijo}grid-k",
                rowData=[],
                columnDefs=[],
                defaultColDef={
                    "filter": True,
                    "floatingFilter": True,
                    "resizable": True,
                    "sortable": True,
                    "editable": False,
                    "minWidth": 120,
                },
                dashGridOptions={
                    "pagination": True,
                    "paginationPageSize": 50,
                    "rowSelection": "multiple",
                    "suppressRowClickSelection": True,
                    "animateRows": True,
                    "immutableData": True,
                    "getRowId": {"function": "params.data.__row_id"},
                    "suppressFieldDotNotation": True,
                },
                style={"height": "600px", "width": "100%"},
                className="ag-theme-alpine",
            )
        )
    ], style={"width": "100%"})


def grid_k_callbacks(
    app,
    prefijo="",
    store_entrada_id="",
    store_editado_id=None,
    store_selected_id=None,
):
    outputs = [
        Output(f"{prefijo}grid-k", "rowData", allow_duplicate=True),
        Output(f"{prefijo}grid-k", "columnDefs", allow_duplicate=True),
    ]
    if store_editado_id:
        outputs.append(Output(store_editado_id, "data"))

    @app.callback(
        outputs,
        Input(store_entrada_id, "data"),
        prevent_initial_call=True
    )
    def actualizar_grid(data):
        if not data:
            out = [[], []]
            if store_editado_id:
                out.append([])
            return out
        print("KEYS DEL PRIMER REGISTRO:", list(data[0].keys()))

        data = [
            {**row, "__row_id": row.get("__row_id", i)}
            for i, row in enumerate(data)
        ]

        selector_col = {
            "headerName": "",
            "field": "__select__",
            "checkboxSelection": True,
            "headerCheckboxSelection": True,
            "width": 45,
            "pinned": "left",
            "sortable": False,
            "filter": False,
            "resizable": False,
            "editable": False,
            "lockPinned": True,
        }

        keys = [k for k in data[0].keys() if k != "__row_id"]
        columnas = []
        for col in keys:
            col_def = {
                "headerName": str(col),
                "field": str(col),
                "editable": False,
            }
            columnas.append(col_def)

        out = [data, [selector_col] + columnas]
        if store_editado_id:
            out.append(data)
        return out

    if store_editado_id:
        @app.callback(
            Output(store_editado_id, "data", allow_duplicate=True),
            Input(f"{prefijo}grid-k", "rowData"),
            State(store_editado_id, "data"),
            prevent_initial_call=True
        )
        def guardar_editado(rowdata, current):
            if rowdata is None:
                raise dash.exceptions.PreventUpdate
            if current == rowdata:
                raise dash.exceptions.PreventUpdate
            return rowdata

    if store_selected_id:
        @app.callback(
            Output(store_selected_id, "data"),
            Input(f"{prefijo}grid-k", "selectedRows"),
            prevent_initial_call=True
        )
        def guardar_seleccion(selected_rows):
            return [
                r.get("__row_id")
                for r in (selected_rows or [])
                if r.get("__row_id") is not None
            ]

    @app.callback(
        Output(f"{prefijo}grid-k", "rowData", allow_duplicate=True),
        Output(f"{prefijo}grid-k", "columnDefs", allow_duplicate=True),
        Input(f"{prefijo}trigger-proceso-k", "data"),
        prevent_initial_call=True
    )
    def limpiar_grid(trigger):
        if not trigger:
            raise dash.exceptions.PreventUpdate
        return [], []

    @app.callback(
        Output(f"{prefijo}grid-k", "rowData", allow_duplicate=True),
        Output(f"{prefijo}grid-k", "columnDefs", allow_duplicate=True),
        Input(f"{prefijo}store-consultar-bd-k", "data"),
        prevent_initial_call=True
    )
    def cargar_desde_bd(data):
        if not data:
            raise dash.exceptions.PreventUpdate

        selector_col = {
            "headerName": "",
            "field": "__select__",
            "checkboxSelection": True,
            "headerCheckboxSelection": True,
            "width": 45,
            "pinned": "left",
            "sortable": False,
            "filter": False,
            "resizable": False,
            "editable": False,
            "lockPinned": True,
        }

        keys = [k for k in data[0].keys() if k != "__row_id"]
        columnas = [{"headerName": str(col), "field": str(col), "editable": True} for col in keys]

        return data, [selector_col] + columnas