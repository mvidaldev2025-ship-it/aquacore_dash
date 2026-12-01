# components/proyecciones/tabla_proyeccion.py
from dash import html, dcc, Input, Output
import dash_bootstrap_components as dbc
import dash


def tabla_proyeccion_layout(prefijo=""):
    return html.Div([
        html.Div([
            html.Span("Tabla de datos",
                      style={"fontSize": "12px", "fontWeight": "500",
                             "borderLeft": "3px solid #185FA5",
                             "paddingLeft": "8px"}),
            dbc.Button(html.I(className="fas fa-expand"),
                       id=f"{prefijo}tproy-btn-expandir",
                       size="sm", color="link",
                       style={"fontSize": "12px",
                              "color": "var(--color-text-tertiary)",
                              "padding": "2px 6px"})
        ], style={"display": "flex", "alignItems": "center",
                  "justifyContent": "space-between",
                  "marginBottom": "10px"}),

        html.Div(id=f"{prefijo}proy-tabla",
                 style={"overflowX": "auto"}),

        dbc.Modal([
            dbc.ModalHeader(html.H5("Tabla de datos")),
            dbc.ModalBody(
                html.Div(id=f"{prefijo}proy-tabla-modal",
                         style={"overflowX": "auto"})
            )
        ], id=f"{prefijo}tproy-modal", is_open=False, size="xl"),

    ], style={"background": "var(--color-background-primary)",
              "border": "0.5px solid var(--color-border-tertiary)",
              "borderRadius": "var(--border-radius-lg)",
              "padding": "12px 14px"})


def _construir_tabla_html(reales):
    if not reales:
        return html.P("Sin datos.", className="text-muted")

    th = {"padding": "5px 8px", "backgroundColor": "#1a1a2e",
          "color": "white", "fontWeight": "500", "fontSize": "11px"}
    td = {"padding": "5px 8px", "fontSize": "11px",
          "borderBottom": "0.5px solid var(--color-border-tertiary)"}
    td_r = {**td, "textAlign": "right"}
    

    def badge(val):
        if val is None:
            return "—"
        color = "#1D9E75" if val > 0 else "#E24B4A"
        return html.Span(f"{val:+.1f}%",
                         style={"color": color, "fontWeight": "500"})
    
    # Separar en tres grupos
    puntos_reales  = [r for r in reales if not r.get("proyectado") and not r.get("sensibilidad")]
    puntos_modelo  = [r for r in reales if r.get("proyectado") and not r.get("sensibilidad")]
    puntos_sensi   = [r for r in reales if r.get("sensibilidad")]
    
    reales_count = len(puntos_reales)
    todos = puntos_reales + puntos_modelo + puntos_sensi
    
    
    filas = []
    for i, r in enumerate(todos):
        es_modelo      = r.get("proyectado", False) and not r.get("sensibilidad")
        es_sensibilidad = r.get("sensibilidad", False)
        es_ultimo_real  = (not es_modelo and not es_sensibilidad and i == reales_count - 1)

        if es_sensibilidad:
            bg = "#FAEEDA"
        elif es_modelo:
            bg = "#E6F1FB"
        else:
            bg = "inherit"

        def dia_cell(r, es_ultimo_real, es_modelo, es_sensibilidad):
            contenido = [str(r.get("dia", "—"))]
            if es_ultimo_real:
                contenido.append(html.Span(" ★", style={"color": "#185FA5", "fontSize": "10px"}))
            if es_modelo:
                contenido.append(html.Span(" modelo", style={
                    "fontSize": "9px", "padding": "1px 5px",
                    "borderRadius": "3px", "fontWeight": "500",
                    "marginLeft": "4px",
                    "background": "#B5D4F4", "color": "#0C447C"
                }))
            if es_sensibilidad:
                contenido.append(html.Span(" sensi", style={
                    "fontSize": "9px", "padding": "1px 5px",
                    "borderRadius": "3px", "fontWeight": "500",
                    "marginLeft": "4px",
                    "background": "#FAC775", "color": "#633806"
                }))
            return html.Td(contenido, style=td)

        sob   = r.get("sob")
        venta = r.get("venta_total", 0) or 0
        costo = r.get("costo_total", 0) or 0
        utilidad = venta - costo

        filas.append(html.Tr([
            dia_cell(r, es_ultimo_real, es_modelo, es_sensibilidad),
            html.Td(str(r.get("gr", "—")), style=td_r),
            html.Td(f"{sob*100:.1f}%" if sob else "—", style=td_r),
            html.Td(f"{r.get('lb', 0):,.0f}" if r.get("lb") else "—", style=td_r),
            html.Td(str(r.get("costo_libra", "—")), style=td_r),
            html.Td(str(r.get("precio_libra", "—")), style=td_r),
            html.Td(f"${costo:,.0f}" if costo else "—", style=td_r),
            html.Td(f"${venta:,.0f}" if venta else "—", style=td_r),
            html.Td(f"${utilidad:,.0f}",
                    style={**td_r, "color": "#1D9E75" if utilidad >= 0 else "#E24B4A"}),
            html.Td(badge(r.get("margen")), style=td_r),
            html.Td(badge(r.get("margen_anual")), style=td_r),
        ], style={"background": bg}))

    return html.Table([
        html.Thead(html.Tr([
            html.Th("Día",      style={**th, "textAlign": "left"}),
            html.Th("Gr",       style={**th, "textAlign": "right"}),
            html.Th("Sob%",     style={**th, "textAlign": "right"}),
            html.Th("Lb",       style={**th, "textAlign": "right"}),
            html.Th("C.Libra",  style={**th, "textAlign": "right"}),
            html.Th("P.Libra",  style={**th, "textAlign": "right"}),
            html.Th("C.Total",  style={**th, "textAlign": "right"}),
            html.Th("V.Total",  style={**th, "textAlign": "right"}),
            html.Th("Utilidad", style={**th, "textAlign": "right"}),
            html.Th("Margen",   style={**th, "textAlign": "right"}),
            html.Th("M.Anual",  style={**th, "textAlign": "right"}),
        ])),
        html.Tbody(filas)
    ], style={"width": "100%", "borderCollapse": "collapse",
              "minWidth": "900px"})


def tabla_proyeccion_callbacks(app, prefijo=""):

    @app.callback(
        Output(f"{prefijo}proy-tabla", "children"),
        Input(f"{prefijo}proy-store-reales", "data"),
        Input(f"{prefijo}proy-store-proyeccion", "data"),
        prevent_initial_call=True
    )
    def construir_tabla(reales, proyeccion):
        todos = (reales or []) + (proyeccion or [])
        todos = sorted(todos, key=lambda x: x.get("dia", 0))
        return _construir_tabla_html(todos)

    @app.callback(
        Output(f"{prefijo}tproy-modal", "is_open"),
        Input(f"{prefijo}tproy-btn-expandir", "n_clicks"),
        Input(f"{prefijo}proy-store-reales", "data"),
        dash.State(f"{prefijo}tproy-modal", "is_open"),
        prevent_initial_call=True
    )
    def toggle_modal(n, reales, is_open):
        from dash import ctx
        if ctx.triggered_id == f"{prefijo}tproy-btn-expandir":
            return not is_open
        return is_open

    @app.callback(
        Output(f"{prefijo}proy-tabla-modal", "children"),
        Input(f"{prefijo}proy-store-reales", "data"),
        Input(f"{prefijo}proy-store-proyeccion", "data"),
        prevent_initial_call=True
    )
    def construir_tabla_modal(reales, proyeccion):
        todos = (reales or []) + (proyeccion or [])
        todos = sorted(todos, key=lambda x: x.get("dia", 0))
        return _construir_tabla_html(todos)