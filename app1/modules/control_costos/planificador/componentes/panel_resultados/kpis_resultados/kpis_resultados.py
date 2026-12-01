# modules/control_costos/planificador/componentes/panel_resultados/kpis_resultados/kpis_resultados.py
from dash import html


def kpis_resultados_layout(data):
    margen = data['precio_promedio'] - data['costo_libra']
    margen_lb_bal = data['precio_promedio'] - (data['costo_total'] - data['costo_cap']) / data['libras_total']

    def card(label, valor, color_barra, sub_label, sub_valor, verde_main=False, verde_sub=False):
        return html.Div([
            html.Div(style={"width": "32px", "height": "3px", "borderRadius": "2px",
                            "background": color_barra, "marginBottom": "6px"}),
            html.Div(label, style={"fontSize": "11px", "color": "var(--color-text-secondary)",
                                   "fontWeight": "500", "textTransform": "uppercase",
                                   "letterSpacing": ".04em", "marginBottom": "4px"}),
            html.Div(valor, style={"fontSize": "22px", "fontWeight": "600",
                                   "color": "#3B6D11" if verde_main else "var(--color-text-primary)"}),
            html.Hr(style={"margin": "8px 0", "borderColor": "var(--color-border-tertiary)"}),
            html.Div([
                html.Span(sub_label, style={"fontSize": "11px", "color": "var(--color-text-tertiary)"}),
                html.Span(sub_valor, style={"fontSize": "15px", "fontWeight": "500",
                                            "color": "#3B6D11" if verde_sub else "var(--color-text-primary)"})
            ], style={"display": "flex", "flexDirection": "column", "gap": "2px"})
        ], style={"background": "var(--color-background-card)",
                  "border": "0.5px solid var(--color-border-tertiary)",
                  "borderRadius": "10px", "padding": "14px 16px"})

    return html.Div([
        card("Precio promedio",   f"${data['precio_promedio']:.4f}", "#185FA5",
             "Costo libra",       f"${data['costo_libra']:.4f}"),
        card("Margen",            f"${margen:.4f}",                  "#3B6D11",
             "Margen s/ (larva+bal)", f"${margen_lb_bal:.4f}",
             verde_main=True, verde_sub=True),
        card("ROE",               f"{data['roe']:.2f}%",             "#3B6D11",
             "ROE anual",         f"{data['roe_anual']:.2f}%",
             verde_main=True, verde_sub=True),
        card("Sob. engorde",      f"{data['sob_engorde']:.2f}%",     "#EF9F27",
             "Sob. neta",         f"{data['sob_neta']:.2f}%"),
    ], style={"display": "grid", "gridTemplateColumns": "repeat(4, 1fr)",
              "gap": "12px", "marginBottom": "12px"})