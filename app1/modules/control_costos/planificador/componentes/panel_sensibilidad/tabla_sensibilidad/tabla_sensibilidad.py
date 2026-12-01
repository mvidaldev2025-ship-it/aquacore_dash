# modules/control_costos/planificador/componentes/panel_sensibilidad/tabla_sensibilidad/tabla_sensibilidad.py
from dash import html


COLORES = {
    "rojo":    "#A32D2D",
    "naranja": "#EF9F27",
    "verde":   "#3B6D11"
}

BG_COLORES = {
    "rojo":    "#fdf0f0",
    "naranja": "#fdf6e3",
    "verde":   "#f0f4f0"
}


def tabla_sensibilidad_layout(sensibilidad):

    def fila(item):
        color  = COLORES[item["color"]]
        bg     = BG_COLORES[item["color"]]
        pct    = abs(item["variacion"])
        signo  = "+" if item["variacion"] > 0 else ""

        return html.Tr([
            html.Td([
                html.Span("●", style={"color": color, "marginRight": "5px"}),
                item["variable"]
            ], style={"fontSize": "12px", "color": "#555555"}),
            html.Td(item["actual"],
                    style={"fontSize": "12px", "textAlign": "right", "color": "#1a1a2e"}),
            html.Td(item["limite"],
                    style={"fontSize": "12px", "textAlign": "right", "fontWeight": "500", "color": "#1a1a2e"}),
            html.Td(f"{signo}{item['variacion']:.1f}%",
                    style={"fontSize": "12px", "textAlign": "right",
                           "color": color, "fontWeight": "500"}),
            html.Td(
                html.Div(
                    html.Div(style={
                        "width": f"{min(pct, 100)}%",
                        "height": "8px",
                        "borderRadius": "4px",
                        "background": color
                    }),
                    style={"width": "100%", "background": "#eeeeee",
                           "borderRadius": "4px", "height": "8px"}
                ),
                style={"width": "80px", "padding": "6px 10px"}
            )
        ], style={"background": bg, "borderBottom": "0.5px solid #dddddd"})

    return html.Div([
        html.Div("Punto de quiebre por variable",
                 style={"fontSize": "12px", "fontWeight": "500", "marginBottom": "8px", "color": "#1a1a2e"}),
        html.Table([
            html.Thead(html.Tr([
                html.Th("Variable",  style={"fontSize": "11px", "textAlign": "left",  "padding": "6px 10px", "borderBottom": "1px solid #cccccc", "color": "#1a1a2e"}),
                html.Th("Actual",    style={"fontSize": "11px", "textAlign": "right", "padding": "6px 10px", "borderBottom": "1px solid #cccccc", "color": "#1a1a2e"}),
                html.Th("Límite",    style={"fontSize": "11px", "textAlign": "right", "padding": "6px 10px", "borderBottom": "1px solid #cccccc", "color": "#1a1a2e"}),
                html.Th("Variación", style={"fontSize": "11px", "textAlign": "right", "padding": "6px 10px", "borderBottom": "1px solid #cccccc", "color": "#1a1a2e"}),
                html.Th("Margen",    style={"fontSize": "11px", "textAlign": "left",  "padding": "6px 10px", "borderBottom": "1px solid #cccccc", "color": "#1a1a2e"}),
            ])),
            html.Tbody([fila(item) for item in sensibilidad])
        ], style={"width": "100%", "borderCollapse": "collapse"})
    ], style={"background": "white",
              "border": "0.5px solid #dddddd",
              "borderRadius": "8px", "padding": "10px 14px"})
