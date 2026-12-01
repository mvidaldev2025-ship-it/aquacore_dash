from dash import html


def tabla_eventos_layout(data):

    def fila_evento(ev):
        color = "#EF9F27" if "Raleo" in ev["label"] else "#639922"
        bg = "#FAEEDA" if "Raleo" in ev["label"] else "#EAF3DE"
        return html.Tr([
            html.Td([
                html.Span("●", style={"color": color, "marginRight": "5px"}),
                ev["label"]
            ], style={"fontSize": "12px", "color": "#1a1a2e"}),
            html.Td(ev.get("tipo", "entero").capitalize(), style={"fontSize": "12px", "textAlign": "center", "color": "#1a1a2e"}),
            html.Td(f"{ev['cam_m2']:.2f}", style={"fontSize": "12px", "textAlign": "right", "color": "#1a1a2e"}),
            html.Td(f"{ev['gramos']:.2f}", style={"fontSize": "12px", "textAlign": "right", "color": "#1a1a2e"}),
            html.Td(f"{ev['libras']:,.2f}", style={"fontSize": "12px", "textAlign": "right", "color": "#1a1a2e"}),
            html.Td(f"${ev['precio']:.4f}", style={"fontSize": "12px", "textAlign": "right", "color": "#1a1a2e"}),
            html.Td(f"${ev['venta']:,.2f}", style={"fontSize": "12px", "textAlign": "right", "color": "#1a1a2e"}),
        ], style={"background": bg})

    fila_total = html.Tr([
        html.Td("Total / Gr neto pond.", style={"fontSize": "12px", "fontWeight": "500", "color": "#1a1a2e"}),
        html.Td("", style={"fontSize": "12px"}),
        html.Td(f"{sum(ev['cam_m2'] for ev in data['eventos']):.2f}", style={"fontSize": "12px", "fontWeight": "500", "textAlign": "right", "color": "#1a1a2e"}),
        html.Td(f"{data['gramos_neto']:.2f}", style={"fontSize": "12px", "fontWeight": "500", "textAlign": "right", "color": "#1a1a2e"}),
        html.Td(f"{data['libras_total']:,.2f}", style={"fontSize": "12px", "fontWeight": "500", "textAlign": "right", "color": "#1a1a2e"}),
        html.Td(f"${data['precio_promedio']:.4f}", style={"fontSize": "12px", "fontWeight": "500", "textAlign": "right", "color": "#1a1a2e"}),
        html.Td(f"${data['venta_total']:,.2f}", style={"fontSize": "12px", "fontWeight": "500", "textAlign": "right", "color": "#1a1a2e"}),
    ], style={"borderTop": "1.5px solid #cccccc", "background": "#f5f5f5"})

    return html.Div([
        html.Div("Desglose por evento",
                 style={"fontSize": "12px", "fontWeight": "500", "marginBottom": "8px", "color": "#1a1a2e"}),
        html.Table([
            html.Thead(html.Tr([
                html.Th("Evento",  style={"fontSize": "11px", "textAlign": "left",   "padding": "6px 10px", "borderBottom": "0.5px solid #cccccc", "color": "#1a1a2e"}),
                html.Th("Tipo",    style={"fontSize": "11px", "textAlign": "center", "padding": "6px 10px", "borderBottom": "0.5px solid #cccccc", "color": "#1a1a2e"}),
                html.Th("Cam m²", style={"fontSize": "11px", "textAlign": "right",  "padding": "6px 10px", "borderBottom": "0.5px solid #cccccc", "color": "#1a1a2e"}),
                html.Th("Gramos",  style={"fontSize": "11px", "textAlign": "right",  "padding": "6px 10px", "borderBottom": "0.5px solid #cccccc", "color": "#1a1a2e"}),
                html.Th("Libras",  style={"fontSize": "11px", "textAlign": "right",  "padding": "6px 10px", "borderBottom": "0.5px solid #cccccc", "color": "#1a1a2e"}),
                html.Th("Precio",  style={"fontSize": "11px", "textAlign": "right",  "padding": "6px 10px", "borderBottom": "0.5px solid #cccccc", "color": "#1a1a2e"}),
                html.Th("Venta",   style={"fontSize": "11px", "textAlign": "right",  "padding": "6px 10px", "borderBottom": "0.5px solid #cccccc", "color": "#1a1a2e"}),
            ])),
            html.Tbody(
                [fila_evento(ev) for ev in data["eventos"]] + [fila_total]
            )
        ], style={"width": "100%", "borderCollapse": "collapse"})
    ], style={"background": "white",
              "border": "0.5px solid #dddddd",
              "borderRadius": "8px", "padding": "10px 14px"})
