# modules/control_costos/planificador/componentes/panel_sensibilidad/grafica_tornado/grafica_tornado.py
from dash import html


COLORES = {
    "rojo":    "#A32D2D",
    "naranja": "#EF9F27",
    "verde":   "#185FA5"
}


def grafica_tornado_layout(sensibilidad):

    max_pct = max(abs(item["variacion"]) for item in sensibilidad) if sensibilidad else 1

    def barra(item):
        pct    = abs(item["variacion"])
        color  = COLORES[item["color"]]
        ancho  = pct / max_pct * 100
        signo  = "+" if item["variacion"] > 0 else ""

        return html.Div([
            html.Div(item["variable"],
                     style={"fontSize": "11px", "color": "var(--color-text-secondary)",
                            "width": "110px", "textAlign": "right", "flexShrink": "0"}),
            html.Div([
                html.Div([
                    html.Div(f"{signo}{pct:.1f}%",
                             style={"fontSize": "10px", "fontWeight": "500",
                                    "color": "#fff", "paddingRight": "6px"})
                ], style={
                    "width": f"{ancho}%",
                    "minWidth": "40px",
                    "height": "20px",
                    "background": color,
                    "borderRadius": "4px",
                    "display": "flex",
                    "alignItems": "center",
                    "justifyContent": "flex-end"
                }),
            ], style={"flex": "1", "background": "var(--color-background-secondary)",
                      "borderRadius": "4px", "height": "20px",
                      "display": "flex", "alignItems": "center"})
        ], style={"display": "flex", "alignItems": "center",
                  "gap": "8px", "marginBottom": "8px"})

    return html.Div([
        html.Div("Gráfica tornado — % variación al quiebre",
                 style={"fontSize": "12px", "fontWeight": "500", "marginBottom": "12px"}),
        html.Div([barra(item) for item in sensibilidad]),
        html.Div("Barras más cortas = variables más sensibles = mayor riesgo",
                 style={"fontSize": "10px", "color": "var(--color-text-tertiary)",
                        "marginTop": "8px"})
    ], style={"background": "var(--color-background-card)",
              "border": "0.5px solid var(--color-border-tertiary)",
              "borderRadius": "8px", "padding": "10px 14px"})