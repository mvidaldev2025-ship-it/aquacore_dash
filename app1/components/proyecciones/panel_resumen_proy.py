# components/proyecciones/panel_resumen_proy.py
from dash import html, Input, Output
import dash_bootstrap_components as dbc
import dash


def panel_resumen_proy_layout(prefijo=""):
    return html.Div([
        html.Div([
            html.Span("Resumen actual",
                      style={"fontSize": "12px", "fontWeight": "500",
                             "borderLeft": "3px solid #185FA5",
                             "paddingLeft": "8px"}),
        ], style={"marginBottom": "10px"}),

        html.Div([
            html.Div([
                html.Div("Día actual", style={"fontSize": "11px",
                         "color": "var(--color-text-secondary)"}),
                html.Div(id=f"{prefijo}proy-res-dia",
                         style={"fontSize": "17px", "fontWeight": "500"})
            ], style={"background": "var(--color-background-secondary)",
                      "borderRadius": "var(--border-radius-md)",
                      "padding": "8px 10px"}),
            html.Div([
                html.Div("Gramos", style={"fontSize": "11px",
                         "color": "var(--color-text-secondary)"}),
                html.Div(id=f"{prefijo}proy-res-gr",
                         style={"fontSize": "17px", "fontWeight": "500"})
            ], style={"background": "var(--color-background-secondary)",
                      "borderRadius": "var(--border-radius-md)",
                      "padding": "8px 10px"}),
            html.Div([
                html.Div("Sobrevivencia", style={"fontSize": "11px",
                         "color": "var(--color-text-secondary)"}),
                html.Div(id=f"{prefijo}proy-res-sob",
                         style={"fontSize": "17px", "fontWeight": "500"})
            ], style={"background": "var(--color-background-secondary)",
                      "borderRadius": "var(--border-radius-md)",
                      "padding": "8px 10px"}),
            html.Div([
                html.Div("Libras", style={"fontSize": "11px",
                         "color": "var(--color-text-secondary)"}),
                html.Div(id=f"{prefijo}proy-res-lb",
                         style={"fontSize": "17px", "fontWeight": "500"})
            ], style={"background": "var(--color-background-secondary)",
                      "borderRadius": "var(--border-radius-md)",
                      "padding": "8px 10px"}),
            html.Div([
                html.Div("Costo lb", style={"fontSize": "11px",
                         "color": "var(--color-text-secondary)"}),
                html.Div(id=f"{prefijo}proy-res-costo-lb",
                         style={"fontSize": "17px", "fontWeight": "500"})
            ], style={"background": "var(--color-background-secondary)",
                      "borderRadius": "var(--border-radius-md)",
                      "padding": "8px 10px"}),
            html.Div([
                html.Div("Precio lb", style={"fontSize": "11px",
                         "color": "var(--color-text-secondary)"}),
                html.Div(id=f"{prefijo}proy-res-precio-lb",
                         style={"fontSize": "17px", "fontWeight": "500"})
            ], style={"background": "var(--color-background-secondary)",
                      "borderRadius": "var(--border-radius-md)",
                      "padding": "8px 10px"}),
        
                  
                html.Div([
                    html.Div("Hectáreas", style={"fontSize": "11px",
                      "color": "var(--color-text-secondary)"}),
                    html.Div(id=f"{prefijo}proy-res-ha",
                             style={"fontSize": "17px", "fontWeight": "500"})
                ], style={"background": "var(--color-background-secondary)",
                          "borderRadius": "var(--border-radius-md)",
                          "padding": "8px 10px"}),
                html.Div([
                    html.Div("FCA", style={"fontSize": "11px",
                                           "color": "var(--color-text-secondary)"}),
                    html.Div(id=f"{prefijo}proy-res-fca",
                             style={"fontSize": "17px", "fontWeight": "500"})
                    ], style={"background": "var(--color-background-secondary)",
                              "borderRadius": "var(--border-radius-md)",
                              "padding": "8px 10px"}),
                    ], style={"display": "grid", "gridTemplateColumns": "1fr 1fr",
                              "gap": "6px", "marginBottom": "6px"}),

        html.Div([
            html.Div("Margen estimado", style={"fontSize": "11px",
                     "color": "var(--color-text-secondary)"}),
            html.Div(id=f"{prefijo}proy-res-margen",
                     style={"fontSize": "17px", "fontWeight": "500"})
        ], style={"background": "var(--color-background-secondary)",
                  "borderRadius": "var(--border-radius-md)",
                  "padding": "8px 10px", "textAlign": "center"}),

    ], style={"background": "var(--color-background-primary)",
              "border": "0.5px solid var(--color-border-tertiary)",
              "borderRadius": "var(--border-radius-lg)",
              "padding": "12px 14px"})


def panel_resumen_proy_callbacks(app, prefijo=""):

    @app.callback(
       Output(f"{prefijo}proy-res-dia", "children"),
       Output(f"{prefijo}proy-res-gr", "children"),
       Output(f"{prefijo}proy-res-sob", "children"),
       Output(f"{prefijo}proy-res-lb", "children"),
       Output(f"{prefijo}proy-res-costo-lb", "children"),
       Output(f"{prefijo}proy-res-precio-lb", "children"),
       Output(f"{prefijo}proy-res-ha", "children"),
       Output(f"{prefijo}proy-res-fca", "children"),
       Output(f"{prefijo}proy-res-margen", "children"),
       Input(f"{prefijo}proy-store-reales", "data"),
       prevent_initial_call=True
    )
    def actualizar_resumen(reales):
        if not reales:
            return "—", "—", "—", "—", "—", "—", "—"
        ultimo = reales[-1]
        margen = ultimo.get("margen")
        color  = "#1D9E75" if margen and margen > 0 else "#E24B4A"
        sob    = ultimo.get("sob")
        ha  = ultimo.get("hectareas")
        fca = ultimo.get("fca")
        return (
            str(ultimo.get("dia", "—")),
            str(ultimo.get("gr", "—")),
            f"{sob*100:.1f}%" if sob else "—",
            f"{ultimo.get('lb', 0):,.0f}" if ultimo.get("lb") else "—",
            str(ultimo.get("costo_libra", "—")),
            str(ultimo.get("precio_libra", "—")),
            f"{ha:.2f} ha" if ha else "—",
            f"{fca:.2f}" if fca else "—",
            html.Span(
                f"{margen:+.1f}%" if margen else "—",
                style={"color": color}
            )
        )