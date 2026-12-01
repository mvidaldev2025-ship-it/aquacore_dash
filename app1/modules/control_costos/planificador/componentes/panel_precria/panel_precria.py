from dash import html, dcc, Input, Output, State, no_update
import dash_bootstrap_components as dbc

from ...componentes.panel_inputs.input_general.input_general import input_general_layout
from ...logica.procesador_precria import ProcesadorPrecria


CAMPOS_PRECRIA = [
    ("hectareas-pre",           "hectareas_pre",           "Hectareas-Pre",           1,       0.01),
    ("cam-pre-pre",             "cam_pre",                 "Anim. Siembra",           2500000, 1),
    ("precio-bal-pre",          "precio_bal_pre",          "Precio Lb Bal-Pre",       0.65,    0.01),
    ("gr-trans-pre",            "gr_trans_pre",            "Gr Trans-Pre",            1,       0.01),
    ("sob-pre",                 "sob_pre",                 "Sob-Pre %",               80,      0.1),
    ("fca-pre",                 "fca_pre",                 "FCA-Pre",                 1.04,    0.01),
    ("precio-millar-larva-pre", "precio_millar_larva_pre", "Precio Millar Larva-Pre", 2.20,    0.01),
    ("dias-pre",                "dias_pre",                "Dias-Pre",                23,      1),
    ("cap-dia-pre",             "cap_dia_pre",             "CAP-Dia-Pre",             40,      0.01),
]

CAMPOS_POR_COLUMNA = 3


def _chip(id_chip, label):
    return html.Div([
        html.Div(label, style={
            "fontSize": "11px", "color": "#888888",
            "textTransform": "uppercase", "letterSpacing": ".03em",
            "marginBottom": "2px"}),
        html.Div("--", id=id_chip, style={
            "fontSize": "16px", "fontWeight": "500", "color": "#1a1a2e"})
    ], style={
        "background": "#f5f5f5",
        "borderRadius": "8px", "padding": "8px 12px",
        "flex": "1", "minWidth": "120px"})


def panel_precria_layout(prefijo=""):
    columnas = []
    for i in range(0, len(CAMPOS_PRECRIA), CAMPOS_POR_COLUMNA):
        col_items = [
            input_general_layout(prefijo, c[0], c[2], c[3], step=c[4])
            for c in CAMPOS_PRECRIA[i:i + CAMPOS_POR_COLUMNA]
        ]
        columnas.append(dbc.Col(col_items, width=4))

    return dbc.Card([
        dbc.CardBody([
            html.H6("Parametros de precria", className="mb-3",
                    style={"fontSize": "13px", "fontWeight": "500", "color": "#1a1a2e"}),
            dbc.Row(columnas),
            html.Hr(),
            html.Div([
                dbc.Button(
                    [html.I(className="fas fa-calculator me-2"), "Calcular precria"],
                    id=f"{prefijo}btn-calcular-pre",
                    color="success",
                    n_clicks=0
                ),
            ], style={"display": "flex", "justifyContent": "flex-end"}),
            html.Div([
                html.Div([
                    _chip(f"{prefijo}chip-animales", "Animales cosechados"),
                    _chip(f"{prefijo}chip-biomasa", "Biomasa (lbs)"),
                    _chip(f"{prefijo}chip-costo-total-pre", "Costo total precria"),
                    _chip(f"{prefijo}chip-costo-millar", "Costo millar (ref)"),
                ], style={"display": "flex", "gap": "8px", "flexWrap": "wrap"})
            ], id=f"{prefijo}contenedor-chips-pre",
               style={"marginTop": "10px", "display": "none"}),
            html.Div([
                dbc.Checklist(
                    id=f"{prefijo}switch-usar-precria",
                    options=[{"label": "Usar precria en simulador", "value": True}],
                    value=[],
                    switch=True,
                    style={"fontSize": "13px"}
                ),
                html.Span(
                    "Al activar, el costo transferencia se suma al calcular escenario",
                    style={"fontSize": "11px", "color": "#888888", "marginLeft": "auto"}
                ),
            ], style={
                "display": "flex", "alignItems": "center", "gap": "8px",
                "marginTop": "10px", "padding": "8px 12px",
                "background": "#f5f5f5", "borderRadius": "8px"}),
        ])
    ], style={"marginBottom": "16px"})


def panel_precria_callbacks(app, prefijo=""):
    procesador = ProcesadorPrecria()

    states_pre = [State(f"{prefijo}input-{c[0]}", "value") for c in CAMPOS_PRECRIA]

    @app.callback(
        Output(f"{prefijo}store-datos-precria", "data"),
        Output(f"{prefijo}contenedor-chips-pre", "style"),
        Output(f"{prefijo}chip-animales", "children"),
        Output(f"{prefijo}chip-biomasa", "children"),
        Output(f"{prefijo}chip-costo-total-pre", "children"),
        Output(f"{prefijo}chip-costo-millar", "children"),
        Input(f"{prefijo}btn-calcular-pre", "n_clicks"),
        *states_pre,
        prevent_initial_call=True
    )
    def calcular_precria(n, *valores):
        if not n:
            return no_update, no_update, no_update, no_update, no_update, no_update

        inputs = {c[1]: v for c, v in zip(CAMPOS_PRECRIA, valores)}

        if any(v is None for v in inputs.values()):
            return no_update, no_update, "--", "--", "--", "--"

        resultado = procesador.procesar(inputs)

        estilo_visible = {"marginTop": "10px", "display": "block"}

        return (
            resultado,
            estilo_visible,
            f"{resultado['animales_cosechados']:,.0f}",
            f"{resultado['biomasa_lbs']:,.2f}",
            html.Span(f"${resultado['costo_total_pre']:,.2f}", style={"color": "#3B6D11"}),
            html.Span(f"${resultado['costo_millar']:,.2f}", style={"color": "#EF9F27"}),
        )
