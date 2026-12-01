# modules/control_costos/planificador/componentes/panel_resultados/resumen_financiero/resumen_financiero.py
from dash import html


def resumen_financiero_layout(data):
    lt = data['libras_total']
    ct = data['costo_total']
    vt = data['venta_total']
    dias = data.get('dias', 1) or 1
    hectareas = data.get('hectareas', 1) or 1
    ha_dias = dias * hectareas

    th = {"fontSize": "11px", "fontWeight": "600", "padding": "7px 10px",
          "background": "#1a1a2e", "color": "white", "textAlign": "right"}
    th_left = {**th, "textAlign": "left"}

    def fila(label, valor, verde=False, bold=False, sangria=False, separador=False):
        color = "#3B6D11" if verde else "#1a1a2e"
        weight = "600" if bold else "400"
        bg = "#f0f4f0" if separador else "white"
        pad_left = "24px" if sangria else "10px"
        return html.Tr([
            html.Td(label,
                    style={"fontSize": "12px", "padding": f"5px 10px 5px {pad_left}",
                           "fontWeight": weight, "color": color,
                           "borderBottom": "0.5px solid #e0e0e0", "background": bg}),
            html.Td(f"{valor:,.2f}",
                    style={"fontSize": "12px", "padding": "5px 10px", "textAlign": "right",
                           "fontWeight": weight, "color": color,
                           "borderBottom": "0.5px solid #e0e0e0", "background": bg}),
            html.Td(f"${valor/lt:.2f}",
                    style={"fontSize": "12px", "padding": "5px 10px", "textAlign": "right",
                           "color": "#555555",
                           "borderBottom": "0.5px solid #e0e0e0", "background": bg}),
            html.Td(f"{valor/ct*100:.2f}%",
                    style={"fontSize": "12px", "padding": "5px 10px", "textAlign": "right",
                           "color": "#555555",
                           "borderBottom": "0.5px solid #e0e0e0", "background": bg}),
            html.Td(f"{valor/vt*100:.2f}%",
                    style={"fontSize": "12px", "padding": "5px 10px", "textAlign": "right",
                           "color": "#555555",
                           "borderBottom": "0.5px solid #e0e0e0", "background": bg}),
            html.Td(f"${valor/ha_dias:.2f}",
                    style={"fontSize": "12px", "padding": "5px 10px", "textAlign": "right",
                           "color": "#555555",
                           "borderBottom": "0.5px solid #e0e0e0", "background": bg}),
        ])

    return html.Div([
        html.Div("Resumen financiero",
                 style={"fontSize": "12px", "fontWeight": "500", "marginBottom": "8px"}),
        html.Table([
            html.Thead(html.Tr([
                html.Th("Item",        style=th_left),
                html.Th("Valor",       style=th),
                html.Th("$/Lb",        style=th),
                html.Th("% s/ Costo",  style=th),
                html.Th("% s/ Venta",  style=th),
                html.Th("$ HecxDia",   style=th),
            ])),
            html.Tbody([
                fila("Venta Total",      vt,                      verde=True, bold=True, separador=True),
                fila("Costo Total",      ct,                      bold=True,  separador=True),
                fila("Costo Larva",      data['costo_larva'],     sangria=True),
                fila("Costo Balanceado", data['costo_balanceado'],sangria=True),
                fila("Costo CAP",        data['costo_cap'],       sangria=True),
                fila("Costo Transferencia", data.get('costo_transferencia', 0), sangria=True),
                fila("Resultado",        data['resultado'],       verde=True, bold=True, separador=True),
            ])
        ], style={"width": "100%", "borderCollapse": "collapse",
                  "border": "1px solid #d0d0d0", "borderRadius": "8px",
                  "overflow": "hidden"})
    ], style={"background": "var(--color-background-card)",
              "border": "0.5px solid var(--color-border-tertiary)",
              "borderRadius": "8px", "padding": "10px 14px"})