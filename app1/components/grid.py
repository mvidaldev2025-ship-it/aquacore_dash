# components/grid.py
from dash import html, dcc, Input, Output, State
import dash_ag_grid as dag
import dash


def grid_layout(
    prefijo="",
    store_entrada_id="",
    fixed_first_n=0,
    altura="600px",
    tema="ag-theme-alpine",
    editable=True,
    paginacion=False,
    color_header="#1a1a2e",
    color_header_texto="white"
):
    return html.Div([
        html.Div(id=f"{prefijo}grid-titulo"),
        dcc.Loading(
            type="default",
            children=html.Div(
                dag.AgGrid(
                    id=f"{prefijo}grid",
                    rowData=[],
                    columnDefs=[],
                    defaultColDef={
                        "filter": True,
                        "floatingFilter": True,
                        "resizable": True,
                        "sortable": True,
                        "editable": editable,
                        "minWidth": 120,
                    },
                    dashGridOptions={
                        "pagination": paginacion,
                        "rowSelection": "multiple",
                        "suppressRowClickSelection": True,
                        "rowMultiSelectWithClick": False,
                        "animateRows": True,
                        "immutableData": True,
                        "getRowId": {"function": "params.data.__row_id"},
                    },
                    style={"height": altura, "width": "100%"},
                    className=tema,
                ),
                style={"width": "100%", "overflowX": "auto"}
            )
        ),
    ], style={"width": "100%"})


def grid_callbacks(
    app,
    prefijo="",
    store_entrada_id="",
    store_editado_id=None,
    store_selected_id=None,
    fixed_first_n=0,
    lock_pinned=True
):
    outputs = [
        Output(f"{prefijo}grid", "rowData"),
        Output(f"{prefijo}grid", "columnDefs"),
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
        for i, col in enumerate(keys):
            col_def = {
                "headerName": str(col),
                "field": str(col),
                "editable": True
            }
            if fixed_first_n and i < fixed_first_n:
                col_def["pinned"] = "left"
                if lock_pinned:
                    col_def["lockPinned"] = True
            columnas.append(col_def)

        out = [data, [selector_col] + columnas]
        if store_editado_id:
            out.append(data)
        return out

    if store_editado_id:
        @app.callback(
            Output(store_editado_id, "data", allow_duplicate=True),
            Input(f"{prefijo}grid", "rowData"),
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
            Input(f"{prefijo}grid", "selectedRows"),
            prevent_initial_call=True
        )
        def guardar_seleccion(selected_rows):
            return [
                r.get("__row_id")
                for r in (selected_rows or [])
                if r.get("__row_id") is not None
            ]