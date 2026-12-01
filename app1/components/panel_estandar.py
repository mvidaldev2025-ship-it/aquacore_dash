# components/panel_estandar.py
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
import dash


def panel_estandar_layout(prefijo=""):
    return html.Div([
        # Header
        html.Div([
            html.Span("Curva estándar",
                      style={"fontSize": "12px", "fontWeight": "500"}),
            html.Span("Ajusta para simular escenarios",
                      style={"fontSize": "10px",
                             "color": "var(--color-text-tertiary)",
                             "display": "block"})
        ], style={"borderLeft": "3px solid #1D9E75", "borderRadius": "0",
                  "paddingLeft": "8px", "marginBottom": "12px"}),

        # Sliders
        _slider_row(prefijo, "gr-dia", "Gr / día", 0.29, 0.10, 0.50, 0.01),
        _slider_row(prefijo, "mortalidad", "Mortalidad / día (%)",
                    0.32, 0.001, 1.0, 0.001),
        _slider_row(prefijo, "fca", "FCA estándar", 1.3, 0.8, 2.5, 0.01),
        _slider_row(prefijo, "costo-ap", "Costo AP", 25.0, 10.0, 60.0, 0.5),
        _slider_row(prefijo, "peso-ini", "Peso inicial (gr)",
                    0.5, 0.1, 1.0, 0.05),

        html.Hr(style={"margin": "10px 0"}),

        # Comparación real vs estándar
        html.Div(id=f"{prefijo}pe-comparacion"),

        html.Hr(style={"margin": "10px 0"}),

        # Restaurar
        dbc.Button([html.I(className="fas fa-undo me-2"),
                    "Restaurar desde BD"],
                   id=f"{prefijo}pe-btn-restaurar",
                   color="outline-secondary", size="sm",
                   style={"width": "100%", "fontSize": "11px"}),

        # Stores
        dcc.Store(id=f"{prefijo}pe-store-estandar"),
        dcc.Store(id=f"{prefijo}pe-store-real"),
        dcc.Store(id=f"{prefijo}pe-store-ajustado"),

    ], style={"background": "var(--color-background-primary)",
              "border": "0.5px solid var(--color-border-tertiary)",
              "borderRadius": "var(--border-radius-lg)",
              "padding": "12px 14px"})


def _slider_row(prefijo, slider_id, label, valor, min_v, max_v, step):
    return html.Div([
        html.Div([
            html.Span(label, style={"fontSize": "11px",
                      "color": "var(--color-text-secondary)"}),
            html.Span(str(valor),
                      id=f"{prefijo}pe-val-{slider_id}",
                      style={"fontSize": "11px", "fontWeight": "500",
                             "color": "#185FA5"})
        ], style={"display": "flex", "justifyContent": "space-between"}),
        dcc.Slider(
            id=f"{prefijo}pe-slider-{slider_id}",
            min=min_v, max=max_v, step=step, value=valor,
            marks=None,
            tooltip={"always_visible": False},
            className="mb-1"
        )
    ], style={"marginBottom": "8px"})


def panel_estandar_callbacks(app, prefijo="", trigger_id=None,
                              orquestador=None):

    # CALLBACK 1 — Trigger → cargar estándar y datos reales
    @app.callback(
        Output(f"{prefijo}pe-store-estandar", "data"),
        Output(f"{prefijo}pe-store-real", "data"),
        Output(f"{prefijo}pe-slider-gr-dia", "value"),
        Output(f"{prefijo}pe-slider-mortalidad", "value"),
        Output(f"{prefijo}pe-slider-fca", "value"),
        Output(f"{prefijo}pe-slider-costo-ap", "value"),
        Output(f"{prefijo}pe-slider-peso-ini", "value"),
        Input(trigger_id, "data"),
        prevent_initial_call=True
    )
    def cargar_estandar(trigger):
        if not trigger:
            return [dash.no_update] * 7

        estandar = orquestador.obtener_estandar_vigente()
        if not estandar:
            return [None, None] + [dash.no_update] * 5

        # Datos reales ultimo punto
        datos = orquestador.obtener_datos_grafica(
            empresa=trigger["empresa"],
            sector=trigger["sector"],
            corrida=trigger["corrida"],
            piscinas=trigger["piscinas"],
            col_eje_x="EDAD (EN PISCINA)",
            cols_metricas={
                "fca": "FCA",
                "gramos": "GRAMOS PROMEDIO",
                "sobrevivencia": "SOBREVIVENCIA (TRANSFERIDA)",
                "costo_libra": "COSTO LIBRA"
            }
        )

        
        # Tomar ultimo valor real por metrica promediando piscinas
        real = {}
        if datos:
            for metrica in ["fca", "gramos", "sobrevivencia", "costo_libra"]:
                vals = []
                for pisc_datos in datos["piscinas"].values():
                    v = pisc_datos.get(metrica, [])
                    if v:
                        vals.append(v[-1])
                real[metrica] = round(sum(float(v) for v in vals) / len(vals), 2) if vals else None
            # Agregar ultimo dia
            ultimo_dia = 0
            for pisc_datos in datos["piscinas"].values():
                dias = pisc_datos.get("dias", [])
                if dias:
                    ultimo_dia = max(ultimo_dia, max(dias))
            real["_ultimo_dia"] = ultimo_dia
            
        cap_real = None
        try:
            cap_records = orquestador.obtener_cap_real(
                empresa=trigger["empresa"],
                sector=trigger["sector"],
                corrida=trigger["corrida"],
                piscinas=trigger["piscinas"]
                )
            if cap_records:
                # Promedio del último registro por piscina
                ultimos = {}
                for r in cap_records:
                    pisc = r.get("piscina")
                    ultimos[pisc] = r.get("cap_real", 0)
                vals = [v for v in ultimos.values() if v]
                cap_real = round(sum(vals) / len(vals), 4) if vals else None
        except Exception as e:
            print(f"[panel_estandar] Error CAP real: {e}")
        real["cap_real"] = cap_real
        # CAP estándar de BD
        cap_rec = orquestador.orq_costo_ap.obtener_vigente_empresa_sector(
            trigger["empresa"], trigger["sector"]
            )
        cap_std = float(cap_rec.get("costo_ap", 25.0)) if cap_rec else 25.0
        estandar["_cap_std"] = cap_std  
        
        mort = round(estandar.get("mortalidad_dia", 0.003246753) * 100, 4)

        return (
            estandar,
            real,
            estandar.get("gr_dia", 0.29),
            mort,
            estandar.get("fca", 1.3),
            cap_std,
            estandar.get("peso_inicial_gr", 0.5)
        )
        
                

    # CALLBACK 2 — Actualizar valores mostrados en sliders
    @app.callback(
        Output(f"{prefijo}pe-val-gr-dia", "children"),
        Output(f"{prefijo}pe-val-mortalidad", "children"),
        Output(f"{prefijo}pe-val-fca", "children"),
        Output(f"{prefijo}pe-val-costo-ap", "children"),
        Output(f"{prefijo}pe-val-peso-ini", "children"),
        Input(f"{prefijo}pe-slider-gr-dia", "value"),
        Input(f"{prefijo}pe-slider-mortalidad", "value"),
        Input(f"{prefijo}pe-slider-fca", "value"),
        Input(f"{prefijo}pe-slider-costo-ap", "value"),
        Input(f"{prefijo}pe-slider-peso-ini", "value"),
        prevent_initial_call=False
    )
    def actualizar_valores(gr_dia, mort, fca, costo_ap, peso_ini):
        return (str(gr_dia), str(round(mort, 3)),
                str(fca), str(costo_ap), str(peso_ini))

    # CALLBACK 3 — Actualizar comparacion real vs estandar
    @app.callback(
        Output(f"{prefijo}pe-comparacion", "children"),
        Input(f"{prefijo}pe-slider-gr-dia", "value"),
        Input(f"{prefijo}pe-slider-mortalidad", "value"),
        Input(f"{prefijo}pe-slider-fca", "value"),
        Input(f"{prefijo}pe-slider-costo-ap", "value"),
        Input(f"{prefijo}pe-slider-peso-ini", "value"),
        Input("seg-cl-wg-store", "data"),
        State(f"{prefijo}pe-store-real", "data"),
        State(f"{prefijo}pe-store-estandar", "data"),

        prevent_initial_call=True
        )
    def actualizar_comparacion(gr_dia, mortalidad, fca, costo_ap,
                            peso_ini, store_cl, real, estandar):
        if not real:
            return html.P("Consulta una piscina para ver comparación.",
                          style={"fontSize": "11px",
                             "color": "var(--color-text-tertiary)"})
        # Calcular estándar en el último día real
        ultimo_dia = real.get("_ultimo_dia", 0)
        std_gr = round(peso_ini + gr_dia * ultimo_dia, 2)
        sob_std    = round(1 - estandar.get("mortalidad_dia", 0) * ultimo_dia, 4)
        
        # Sacar std costo libra del store del widget
        std_cl = None
        if store_cl:
            curvas   = store_cl.get("curvas_std", {})
            vals_std = curvas.get("Estándar", [])
            dias_std = store_cl.get("dias_std", [])
            if vals_std and dias_std:
                for i, d in enumerate(dias_std):
                    if d >= ultimo_dia and i < len(vals_std):
                        std_cl = vals_std[i]
                        break
        
        
        filas = [
            ("FCA", fca, real.get("fca"), True),
            ("Gramos", std_gr, real.get("gramos"), False),
            ("Sobrevivencia", round(1 - estandar.get("mortalidad_dia", 0) * ultimo_dia, 4),
                 real.get("sobrevivencia"),False),
            ("Costo AP",     costo_ap, real.get("cap_real"),      True),
            ("Costo Libra",  std_cl,   real.get("costo_libra"),   True),
        ]

        items = []
        for label, val_std, val_real, invertido in filas:
            if val_std and val_real:
                diff = ((val_real - val_std) / val_std) * 100
                if invertido:
                    color = "success" if diff < 0 else "danger"
                else:
                    color = "danger" if diff < 0 else "success"
                badge = dbc.Badge(f"{diff:+.1f}%", color=color,
                                  style={"fontSize": "10px"})
            else:
                badge = ""

            items.append(html.Div([
                html.Div([
                    html.Span(label, style={"fontSize": "11px",
                              "color": "var(--color-text-secondary)"}),
                    badge
                ], style={"display": "flex", "alignItems": "center",
                           "justifyContent": "space-between",
                           "marginBottom": "2px"}),
                html.Div([
                    html.Span(
                        f"Std: {val_std:.2f}" if val_std else "—",
                        style={"fontSize": "11px", "color": "#1D9E75",
                               "marginRight": "8px"}),
                    html.Span(
                        f"Real: {val_real:.2f}" if val_real else "—",
                        style={"fontSize": "11px", "color": "#185FA5"})
                ], style={"marginBottom": "8px"})
            ]))

        return html.Div(items)

    # CALLBACK 4 — Restaurar desde BD
    @app.callback(
        Output(f"{prefijo}pe-slider-gr-dia", "value",
               allow_duplicate=True),
        Output(f"{prefijo}pe-slider-mortalidad", "value",
               allow_duplicate=True),
        Output(f"{prefijo}pe-slider-fca", "value",
               allow_duplicate=True),
        Output(f"{prefijo}pe-slider-costo-ap", "value",
               allow_duplicate=True),
        Output(f"{prefijo}pe-slider-peso-ini", "value",
               allow_duplicate=True),
        Input(f"{prefijo}pe-btn-restaurar", "n_clicks"),
        State(f"{prefijo}pe-store-estandar", "data"),
        prevent_initial_call=True
    )
    def restaurar(n, estandar):
        if not n or not estandar:
            return [dash.no_update] * 5
        mort = round(estandar.get("mortalidad_dia", 0.003246753) * 100, 4)
        return (
            estandar.get("gr_dia", 0.29),
            mort,
            estandar.get("fca", 1.3),
            estandar.get("_cap_std", 25.0),
            estandar.get("peso_inicial_gr", 0.5)
        )
    # CALLBACK 5 — Sliders → store ajustado
    @app.callback(
        Output(f"{prefijo}pe-store-ajustado", "data"),
        Input(f"{prefijo}pe-slider-gr-dia", "value"),
        Input(f"{prefijo}pe-slider-mortalidad", "value"),
        Input(f"{prefijo}pe-slider-fca", "value"),
        Input(f"{prefijo}pe-slider-costo-ap", "value"),
        Input(f"{prefijo}pe-slider-peso-ini", "value"),
        State(f"{prefijo}pe-store-estandar", "data"),
        prevent_initial_call=True
    )
    def actualizar_store_ajustado(gr_dia, mortalidad, fca, costo_ap, peso_ini, estandar):
        if not estandar:
            return dash.no_update
        return {
            **estandar,
            "gr_dia": gr_dia,
            "mortalidad_dia": mortalidad / 100,
            "fca": fca,
            "costo_ap": costo_ap,
            "peso_inicial_gr": peso_ini
         }
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    