# modules/control_costos/planificador/componentes/modal_cosecha/modal_cosecha.py
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc

from .boton_cancelar.boton_cancelar import boton_cancelar_layout, boton_cancelar_callbacks
from .boton_aceptar.boton_aceptar import boton_aceptar_layout, boton_aceptar_callbacks
from .boton_reset.boton_reset import boton_reset_layout, boton_reset_callbacks

MAX_RALEOS = 5


def _fila_evento(prefijo, sufijo, label, color):
    return html.Div([
        html.Div([
            html.Span(label, style={"fontSize": "12px", "fontWeight": "500", "color": color})
        ], style={"marginBottom": "8px"}),
        dbc.Row([
            dbc.Col([
                html.Label("Cam m²", style={"fontSize": "12px"}),
                dbc.Input(id=f"{prefijo}cam-{sufijo}",
                          type="number", step=0.01,
                          style={"fontSize": "12px"})
            ], width=3),
            dbc.Col([
                html.Label("Gramos", style={"fontSize": "12px"}),
                dbc.Input(id=f"{prefijo}gr-{sufijo}",
                          type="number", step=0.01,
                          style={"fontSize": "12px"})
            ], width=3),
            dbc.Col([
                html.Label("Precio venta", style={"fontSize": "12px"}),
                dbc.Input(id=f"{prefijo}precio-{sufijo}",
                          type="number", step=0.01,
                          style={"fontSize": "12px"})
            ], width=3),
            dbc.Col([
                html.Label("Tipo", style={"fontSize": "12px"}),
                dbc.Select(
                    id=f"{prefijo}tipo-{sufijo}",
                    options=[
                        {"label": "Entero", "value": "entero"},
                        {"label": "Cola",   "value": "cola"},
                    ],
                    value="entero",
                    style={"fontSize": "12px"}
                )
            ], width=3),
        ])
    ], id=f"{prefijo}bloque-{sufijo}",
       style={"border": "0.5px solid var(--color-border-tertiary)",
              "borderLeft": f"3px solid {color}",
              "borderRadius": "6px",
              "padding": "12px",
              "marginBottom": "8px",
              "display": "none"})

def modal_cosecha_layout(prefijo=""):
    filas = []
    for i in range(1, MAX_RALEOS + 1):
        filas.append(_fila_evento(prefijo, f"raleo-{i}", f"Raleo {i}", "#EF9F27"))
    filas.append(_fila_evento(prefijo, "pesca", "Pesca final", "#639922"))

    return html.Div([
        dcc.Store(id=f"{prefijo}store-datos-cosecha"),
        dbc.Modal([
            dbc.ModalHeader(dbc.ModalTitle("Datos de cosecha")),
            dbc.ModalBody([
                # Fila superior
                html.Div([
                    dbc.Checklist(
                        id=f"{prefijo}toggle-precios-bd",
                        options=[{"label": "Precios desde BD", "value": True}],
                        value=[True],
                        switch=True,
                        style={"fontSize": "13px"}
                    ),
                    html.Div([
                        html.Div([
                            html.Label("Núm. raleos", style={"fontSize": "12px"}),
                            dbc.Input(id=f"{prefijo}num-raleos",
                                      type="number", value=1,
                                      min=0, max=MAX_RALEOS, step=1,
                                      style={"fontSize": "12px", "width": "70px",
                                             "textAlign": "center"})
                        ]),
                        dbc.Button([
                            html.I(className="fas fa-sync me-1"), "Generar"
                        ], id=f"{prefijo}btn-generar",
                           color="success", size="sm", n_clicks=0)
                    ], style={"display": "flex", "alignItems": "flex-end", "gap": "10px"})
                ], style={"display": "flex", "justifyContent": "space-between",
                          "alignItems": "center", "padding": "10px 12px",
                          "background": "var(--color-background-secondary)",
                          "borderRadius": "8px", "marginBottom": "12px"}),

                html.Hr(style={"margin": "0 0 12px"}),

                # Filas de raleos y pesca
                html.Div(filas, id=f"{prefijo}contenedor-filas"),

                html.Div(id=f"{prefijo}info-precios",
                         style={"fontSize": "11px",
                                "color": "var(--color-text-tertiary)",
                                "marginTop": "6px"})
            ]),
            dbc.ModalFooter([
                boton_reset_layout(prefijo),
                boton_cancelar_layout(prefijo),
                boton_aceptar_layout(prefijo),
            ])
        ], id=f"{prefijo}modal-cosecha", is_open=False, size="lg"),
    ])


def modal_cosecha_callbacks(app, prefijo="", orquestador=None):

    boton_reset_callbacks(app, prefijo)
    boton_cancelar_callbacks(app, prefijo)
    boton_aceptar_callbacks(app, prefijo, orquestador=orquestador)

    # Abrir modal
    @app.callback(
        Output(f"{prefijo}modal-cosecha", "is_open", allow_duplicate=True),
        Input(f"{prefijo}btn-calcular", "n_clicks"),
        prevent_initial_call=True
    )
    def abrir_modal(n):
        if not n:
            return False
        return True

    # Generar filas según num_raleos y toggle
    @app.callback(
        [Output(f"{prefijo}bloque-raleo-{i}", "style") for i in range(1, MAX_RALEOS + 1)] +
        [Output(f"{prefijo}bloque-pesca", "style")] +
        [Output(f"{prefijo}precio-raleo-{i}", "disabled") for i in range(1, MAX_RALEOS + 1)] +
        [Output(f"{prefijo}precio-pesca", "disabled")] +
        [Output(f"{prefijo}precio-raleo-{i}", "placeholder") for i in range(1, MAX_RALEOS + 1)] +
        [Output(f"{prefijo}precio-pesca", "placeholder")] +
        [Output(f"{prefijo}tipo-raleo-{i}", "disabled") for i in range(1, MAX_RALEOS + 1)] +
        [Output(f"{prefijo}tipo-pesca", "disabled")] +
        [Output(f"{prefijo}info-precios", "children")],
        Input(f"{prefijo}btn-generar", "n_clicks"),
        Input(f"{prefijo}toggle-precios-bd", "value"),
        State(f"{prefijo}num-raleos", "value"),
        prevent_initial_call=True
    )
    def generar_filas(n, precios_bd, num_raleos):
        num_raleos = int(num_raleos or 1)
        desde_bd = bool(precios_bd)


        estilo_visible = {
            "border": "0.5px solid var(--color-border-tertiary)",
            "borderLeft": "3px solid #EF9F27",
            "borderRadius": "6px",
            "padding": "12px",
            "marginBottom": "8px",
            "display": "block"
        }
        estilo_oculto = {**estilo_visible, "display": "none"}
        estilo_pesca  = {**estilo_visible, "borderLeft": "3px solid #639922"}

        estilos_raleos = [
            estilo_visible if i <= num_raleos else estilo_oculto
            for i in range(1, MAX_RALEOS + 1)
        ]


        disabled_precio      = desde_bd
        placeholder_precio   = "— BD —" if desde_bd else ""
        disabled_tipo        = not desde_bd
        
        info = html.Span(
            "Precio se consulta desde BD según gramos y tipo" if desde_bd else "Ingrese el precio manualmente",
            style={"color": "var(--color-text-tertiary)"}
        )

        

        return (estilos_raleos + [estilo_pesca] +
                [disabled_precio] * MAX_RALEOS + [disabled_precio] +
                [placeholder_precio] * MAX_RALEOS + [placeholder_precio] +
                [disabled_tipo] * MAX_RALEOS + [disabled_tipo] +
                [info])