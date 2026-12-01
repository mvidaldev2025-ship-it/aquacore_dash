# components/proyecciones/panel_consola_proy.py
from dash import html, Input, Output
import dash


def panel_consola_proy_layout(prefijo=""):
    return html.Div([
        html.Div([
            html.Span("Consola de parámetros",
                      style={"fontSize": "12px", "fontWeight": "500",
                             "borderLeft": "3px solid #7F77DD",
                             "paddingLeft": "8px"}),
        ], style={"marginBottom": "10px"}),

        html.Div(id=f"{prefijo}proy-consola-contenido",
                 style={"fontFamily": "monospace", "fontSize": "11px",
                        "color": "var(--color-text-secondary)",
                        "lineHeight": "1.8"})

    ], style={"background": "var(--color-background-primary)",
              "border": "0.5px solid var(--color-border-tertiary)",
              "borderRadius": "var(--border-radius-lg)",
              "padding": "12px 14px",
              "marginTop": "10px"})


def panel_consola_proy_callbacks(app, prefijo=""):

    @app.callback(
        Output(f"{prefijo}proy-consola-contenido", "children"),
        Input(f"{prefijo}proy-store-reales", "data"),
        Input(f"{prefijo}proy-store-proyeccion", "data"),
        Input(f"{prefijo}proy-bio-store-estimados", "data"),
        Input(f"{prefijo}proy-store-estadisticos", "data"),
        prevent_initial_call=True
    )
    def actualizar_consola(reales, proyeccion, estimados, estadisticos):
        if not reales:
            return "Sin datos."

        def n(v):
            """Numérico seguro para formatear (None/'' → 0)."""
            try:
                return float(v)
            except (TypeError, ValueError):
                return 0.0

        ultimo = reales[-1]
        lineas = []

    # Último punto real
        lineas.append(html.Div([
            html.Span("── ÚLTIMO PUNTO REAL ──",
                      style={"color": "#185FA5", "fontWeight": "600"})
        ]))
        lineas.append(html.Div(
            f"Día: {ultimo.get('dia')} | Gr: {ultimo.get('gr')} | "
            f"Larvas: {int(n(ultimo.get('larvas_act'))):,} | "
            f"Lb planta: {n(ultimo.get('lb_planta')):,.0f} | "
            f"CAP: {ultimo.get('costo_ap_dia', '—')}"
        ))

        # Estimadores del panel bio
        if estimados:
            lineas.append(html.Div([
                html.Span("── ESTIMADORES (último punto) ──",
                          style={"color": "#BA7517", "fontWeight": "600"})
            ])) 
            lineas.append(html.Div(
                f"Gr/día: {estimados.get('gr_dia', '—')} | "
                f"Mortalidad%/día: {estimados.get('mortalidad', '—')}"
                ))

        # Estadísticos de proyección
        if estadisticos:
            lineas.append(html.Div([
                html.Span("── MODELO DE PROYECCIÓN ──",
                          style={"color": "#7F77DD", "fontWeight": "600"})
            ]))

            # Gramos
            est_gr  = estadisticos.get("est_gr") or {}
            gr_sel  = estadisticos.get("gr_dia") or {}
            lineas.append(html.Div(
                f"Gr/día estimado piscina: {est_gr.get('mu', '—')} "
                f"(R²={est_gr.get('r2', '—')}, n={est_gr.get('n_obs', '—')})"
            ))
            lineas.append(html.Div(
                f"Gr/día usado: {gr_sel.get('valor', '—')} "
                f"[fuente: {gr_sel.get('fuente', '—')}] "
                f"IC: [{gr_sel.get('ic_low', '—')}, {gr_sel.get('ic_high', '—')}]"
            ))

            # Mortalidad
            est_mort  = estadisticos.get("est_mort") or {}
            mort_sel  = estadisticos.get("mortalidad") or {}
            lineas.append(html.Div(
                f"Mort%/día estimada piscina: {est_mort.get('mu', '—')} "
                f"(n={est_mort.get('n_obs', '—')})"
            ))
            lineas.append(html.Div(
                f"Mort%/día usada: {mort_sel.get('valor', '—')} "
                f"[fuente: {mort_sel.get('fuente', '—')}] "
                f"IC: [{mort_sel.get('ic_low', '—')}, {mort_sel.get('ic_high', '—')}]"
            ))

            # CAP
            cap_sel = estadisticos.get("cap") or {}
            lineas.append(html.Div(
                f"CAP estimado: {cap_sel.get('valor', '—')} "
            ))
            lineas.append(html.Div(
                f"CAP usado: {cap_sel.get('valor', '—')} "
                f"[fuente: {cap_sel.get('fuente', '—')}] "
                f"IC: [{cap_sel.get('ic_low', '—')}, {cap_sel.get('ic_high', '—')}]"
            ))

        # Proyecciones
        modelo, sensi = [], []
        if proyeccion:
            modelo = [p for p in proyeccion if not p.get("sensibilidad")]
            sensi  = [p for p in proyeccion if p.get("sensibilidad")]

        if modelo:
            lineas.append(html.Hr(style={"borderColor": "var(--color-border-tertiary)", "margin": "6px 0"}))
            lineas.append(html.Div([
                html.Span("── PROYECCIONES (modelo) ──",
                      style={"color": "#1D9E75", "fontWeight": "600"})
            ]))
            for p in modelo:
                lineas.append(html.Div(
                    f"Día {p.get('dia')}: Gr={p.get('gr')} | "
                    f"Lb={n(p.get('lb')):,.2f} | "
                    f"C.Total=${n(p.get('costo_total')):,.2f} | "
                    f"V.Total=${n(p.get('venta_total')):,.2f} | "
                    f"Margen={p.get('margen')}%  | "
                    f"P.Cam=${n(p.get('precio_camaron')):.4f} | "
                    f"P.Lb=${n(p.get('precio_libra')):.4f} | "
                    f"C.Lb=${n(p.get('costo_libra')):.4f}"
                ))

        if sensi:
            lineas.append(html.Hr(style={"borderColor": "var(--color-border-tertiary)", "margin": "6px 0"}))
            lineas.append(html.Div([
                html.Span("── SENSIBILIDAD ──",
                          style={"color": "#BA7517", "fontWeight": "600"})
            ]))
            for p in sensi:
                lineas.append(html.Div(
                    f"Día {p.get('dia')}: Gr={p.get('gr')} | "
                    f"Lb={n(p.get('lb')):,.2f} | "
                    f"C.Total=${n(p.get('costo_total')):,.2f} | "
                    f"V.Total=${n(p.get('venta_total')):,.2f} | "
                    f"Margen={p.get('margen')}% | "
                    f"P.Cam=${n(p.get('precio_camaron')):.4f} | "
                    f"P.Lb=${n(p.get('precio_libra')):.4f} | "
                    f"C.Lb=${n(p.get('costo_libra')):.4f}",
                    style={"color": "#BA7517"}
                ))

        return lineas