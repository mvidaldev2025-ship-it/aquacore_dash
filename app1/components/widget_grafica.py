# components/widget_grafica.py
import plotly.graph_objects as go
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
import dash


def widget_grafica_layout(prefijo="", titulo=""):
    return html.Div([
        html.Div([
            html.Span(titulo, style={"fontSize": "13px", "fontWeight": "500",
                                     "color": "var(--color-text-primary)"}),
            dbc.Button(html.I(className="fas fa-expand"),
                       id=f"{prefijo}wg-btn-expandir",
                       size="sm", color="link",
                       style={"fontSize": "12px",
                              "color": "var(--color-text-tertiary)",
                              "padding": "2px 6px"})
        ], style={"display": "flex", "alignItems": "center",
                  "justifyContent": "space-between",
                  "marginBottom": "4px"}),

        dcc.Graph(
            id=f"{prefijo}wg-grafica",
            config={"displayModeBar": False},
            style={"height": "420px"},
            figure=_figura_vacia()
        ),

        dbc.Modal([
            dbc.ModalHeader(html.H5(titulo)),
            dbc.ModalBody(
                dcc.Graph(
                    id=f"{prefijo}wg-grafica-modal",
                    config={"displayModeBar": False},
                    style={"height": "500px"},
                    figure=_figura_vacia()
                )
            )
        ], id=f"{prefijo}wg-modal", is_open=False, size="xl"),

        dcc.Store(id=f"{prefijo}wg-store"),

    ], style={"background": "var(--color-background-primary)",
              "border": "0.5px solid var(--color-border-tertiary)",
              "borderRadius": "var(--border-radius-lg)",
              "padding": "12px 14px"})


def _figura_vacia():
    fig = go.Figure()
    fig.update_layout(
        margin=dict(l=40, r=10, t=10, b=40),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.08)",
                   showline=True, linewidth=1, linecolor="rgba(255,255,255,0.2)", mirror=True,
                   zeroline=True, zerolinecolor="rgba(255,255,255,0.3)", zerolinewidth=1,
                   title="Días", color="white"),
        yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.08)",
                   showline=True, linewidth=1, linecolor="rgba(255,255,255,0.2)", mirror=True,
                   zeroline=True, zerolinecolor="rgba(255,255,255,0.3)", zerolinewidth=1,
                   color="white"),
        legend=dict(orientation="h", yanchor="bottom", y=-0.35,
                    xanchor="left", x=0, font=dict(size=11, color="white")),
        showlegend=True
    )
    return fig


COLORES_REALES = [
    "#378ADD", "#1D9E75", "#7F77DD",
    "#D85A30", "#E24B4A", "#BA7517"
]

COLORES_STD = [
    "#E24B4A", "#BA7517", "#085041",
    "#0C447C", "#791F1F", "#633806"
]


def construir_figura(datos_piscinas: dict,
                     dias_std: list,
                     curvas_std: dict,
                     cols_reales: dict,
                     liquidada: bool,
                     colores_reales: list = None,
                     colores_std: list = None,
                     yrange: list = None,
                     desde_cero: bool = False):
    colores_reales = colores_reales or COLORES_REALES
    colores_std    = colores_std    or COLORES_STD
    fig = go.Figure()

    color_idx = 0
    for piscina, datos in datos_piscinas.items():
        dias = datos.get("dias", [])
        for key_real, label_real in cols_reales.items():
            vals = datos.get(key_real, [])
            if dias and vals:
                color = colores_reales[color_idx % len(colores_reales)]
                fig.add_trace(go.Scatter(
                    x=dias, y=vals,
                    mode="lines+markers+text",
                    name=f"{piscina} {label_real}",
                    line=dict(color=color, width=2),
                    marker=dict(size=5, color=color),
                    text=[round(float(v), 2) if v is not None else "" for v in vals],
                    textposition="top center",
                    textfont=dict(size=10, color="white")
                ))
                if liquidada:
                    proy = datos.get("proyeccion", {}).get(key_real, {})
                    dias_p = proy.get("dias", [])
                    vals_p = proy.get("valores", [])
                    if dias_p and vals_p:
                        fig.add_trace(go.Scatter(
                            x=[dias[-1]] + dias_p,
                            y=[vals[-1]] + vals_p,
                            mode="lines+markers",
                            name=f"{piscina} proy.",
                            line=dict(color=color, width=1.5, dash="dot"),
                            marker=dict(size=4, color=color),
                            opacity=0.5,
                            showlegend=False
                        ))
                color_idx += 1

    for i, (key_std, vals_std) in enumerate(curvas_std.items()):
        if dias_std and vals_std:
            color = colores_std[i % len(colores_std)]
            fig.add_trace(go.Scatter(
                x=dias_std, y=vals_std,
                mode="lines",
                name=key_std,
                line=dict(color=color, width=1.5, dash="dash"),
            ))

    yaxis_cfg = dict(showgrid=True, gridcolor="rgba(255,255,255,0.08)",
                     showline=True, linewidth=1, linecolor="rgba(255,255,255,0.2)", mirror=True,
                     zeroline=True, zerolinecolor="rgba(255,255,255,0.3)", zerolinewidth=1,
                     color="white")
    if yrange:
        yaxis_cfg["range"] = yrange
    else:
        valores_y = []
        for piscina, datos in datos_piscinas.items():
            for key_real in cols_reales:
                valores_y.extend(v for v in datos.get(key_real, []) if v is not None)
        for vals_std in curvas_std.values():
            valores_y.extend(v for v in vals_std if v is not None)
            
        if valores_y:
            y_min = 0 if desde_cero else min(valores_y)
            y_max = max(valores_y)
            rango = y_max - y_min
            padding = rango * 0.15 if rango > 0 else abs(y_max) * 0.1 or 1
            yaxis_cfg["range"] = [y_min - padding, y_max + padding * 1.8]

    fig.update_layout(
        margin=dict(l=40, r=10, t=10, b=40),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.08)",
                     showline=True, linewidth=1, linecolor="rgba(255,255,255,0.2)", mirror=True,
                     zeroline=True, zerolinecolor="rgba(255,255,255,0.3)", zerolinewidth=1,
                     title="Días", color="white"),
        yaxis=yaxis_cfg,
        legend=dict(orientation="h", yanchor="bottom", y=-0.35,
                    xanchor="left", x=0, font=dict(size=11, color="white")),
        showlegend=True
    )
    return fig


def _calcular_costo_libra_std(estandar_bio: dict, eco: dict, dias: list):
    """Calcula curva estándar de costo libra combinando parámetros bio y eco"""
    if not estandar_bio or not eco:
        return []

    peso_ini      = estandar_bio.get("peso_inicial_gr", 0.5)
    gr_dia        = estandar_bio.get("gr_dia", 0.29)
    mortalidad    = estandar_bio.get("mortalidad_dia", 0.003246753)
    fca           = estandar_bio.get("fca", 1.3)
    larvas_eng_m2 = estandar_bio.get("larvas_engorde_m2", 11.6)

    larvas_pre_m2      = eco.get("larvas_pre_m2", 14.0)
    costo_larva_millar = eco.get("costo_larva_millar", 2.3)
    precio_bal         = eco.get("precio_bal", 0.45)
    cap                = eco.get("costo_ap", 25.0)

    larvas_pre        = larvas_pre_m2 * 10000
    larvas_eng        = larvas_eng_m2 * 10000
    costo_larva_total = (larvas_pre / 1000) * costo_larva_millar

    resultados = []
    for d in dias:
        if d == 0:
            resultados.append(None)
            continue
        gr  = peso_ini + gr_dia * d
        sob = 1 - mortalidad * d
        if sob <= 0 or gr <= 0:
            resultados.append(None)
            continue
        lb_camaron = larvas_eng * sob * gr / 454
        if lb_camaron <= 0:
            resultados.append(None)
            continue
        costo_bal   = lb_camaron * fca * precio_bal
        costo_ap_t  = cap * d
        costo_total = costo_larva_total + costo_bal + costo_ap_t
        resultados.append(round(costo_total / lb_camaron, 4))
    return resultados


def _calcular_costo_total_std(estandar_bio: dict, eco: dict, dias: list):
    if not estandar_bio or not eco:
        return []

    peso_ini           = estandar_bio.get("peso_inicial_gr", 0.5)
    gr_dia             = estandar_bio.get("gr_dia", 0.29)
    mortalidad         = estandar_bio.get("mortalidad_dia", 0.003246753)
    fca                = estandar_bio.get("fca", 1.3)
    larvas_eng_m2      = estandar_bio.get("larvas_engorde_m2", 11.6)
    larvas_pre_m2      = eco.get("larvas_pre_m2", 14.0)
    costo_larva_millar = eco.get("costo_larva_millar", 2.3)
    precio_bal         = eco.get("precio_bal", 0.45)
    cap                = eco.get("costo_ap", 25.0)
    hectareas          = eco.get("hectareas", 1.0)
    
    larvas_pre        = larvas_pre_m2 * 10000
    larvas_eng        = larvas_eng_m2 * 10000
    costo_larva_total = (larvas_pre / 1000) * costo_larva_millar

    resultados = []
    for d in dias:
        if d == 0:
            resultados.append(None)
            continue
        gr  = peso_ini + gr_dia * d
        sob = 1 - mortalidad * d
        if sob <= 0 or gr <= 0:
            resultados.append(None)
            continue
        lb_camaron  = larvas_eng * sob * gr / 454
        costo_bal   = lb_camaron * fca * precio_bal
        costo_ap_t  = cap * d
        costo_total = (costo_larva_total + costo_bal + costo_ap_t) * hectareas
        resultados.append(round(costo_total, 2))
    return resultados










def widget_grafica_callbacks(app, prefijo="", orquestador=None,
                              trigger_id=None,
                              col_eje_x="EDAD (EN PISCINA)",
                              cols_reales: dict = None,
                              fns_estandar: dict = None,
                              fn_estandar_factory: dict = None,
                              fn_recalcular=None,
                              yrange: list = None,
                              panel_store_id: str = None,
                              panel_economico_store_id: str = None,
                              fn_datos=None,
            desde_cero: bool = False,
                              ):

    # CALLBACK 1 — Trigger → llenar store
    @app.callback(
        Output(f"{prefijo}wg-store", "data"),
        Input(trigger_id, "data"),
        prevent_initial_call=True
    )
    def cargar_store(trigger):
        if not trigger:
            return dash.no_update

        if fn_datos:
            datos = fn_datos(trigger, None)
        else:
            datos = orquestador.obtener_datos_grafica(
                empresa=trigger["empresa"],
                sector=trigger["sector"],
                corrida=trigger["corrida"],
                piscinas=trigger["piscinas"],
                col_eje_x=col_eje_x,
                cols_metricas=cols_reales
                )
        
        

        if not datos:
            return None

        estandar = orquestador.obtener_estandar_vigente(
            empresa=trigger.get("empresa"),
            sector=trigger.get("sector")
            )
        liquidada = datos["liquidada"]
        piscinas  = datos["piscinas"]

        todos_dias = []
        for d in piscinas.values():
            todos_dias.extend(d.get("dias", []))

        if todos_dias:
            inicio   = max(0, int(min(todos_dias)) - 7)
            fin      = max(int(max(todos_dias)) + 22, 105)
            dias_std = list(range(inicio, fin, 7))
        else:
            dias_std = []

        curvas_std = {}
        if fns_estandar and estandar:
            for nombre, fn in fns_estandar.items():
                if fn:
                    curvas_std[nombre] = orquestador.calcular_curva_estandar(
                        fn, estandar, dias_std
                    )
                    
        if fn_estandar_factory and estandar:
            for nombre, factory in fn_estandar_factory.items():
                fn = factory(trigger)
                if fn:
                    curvas_std[nombre] = orquestador.calcular_curva_estandar(
                        fn, estandar, dias_std
                        )
                    
        if fn_recalcular and not curvas_std:
            hectareas = orquestador.obtener_hectareas(
                trigger["empresa"], trigger["sector"],
                trigger["corrida"], trigger["piscinas"]
            )
            eco_default = {
                "larvas_pre_m2":      estandar.get("larvas_pre_m2", 14.0) if estandar else 14.0,
                "costo_larva_millar": estandar.get("costo_larva_millar", 2.3) if estandar else 2.3,
                "precio_bal":         0.45,
                "costo_ap":           25.0,
                "hectareas":          hectareas
            }
            curvas_std["Estándar"] = fn_recalcular(estandar or {}, eco_default, dias_std)

        return {
            "piscinas": piscinas,
            "dias_std": dias_std,
            "curvas_std": curvas_std,
            "cols_reales": cols_reales,
            "liquidada": liquidada,
            "yrange": yrange,
            "desde_cero": desde_cero,
            "estandar": estandar
            }
    # CALLBACK 2 — Store → figura
    @app.callback(
        Output(f"{prefijo}wg-grafica", "figure"),
        Input(f"{prefijo}wg-store", "data"),
        prevent_initial_call=True
    )
    def actualizar_figura(data):
        if not data:
            return _figura_vacia()
        return construir_figura(
            datos_piscinas=data["piscinas"],
            dias_std=data["dias_std"],
            curvas_std=data["curvas_std"],
            cols_reales=data["cols_reales"],
            liquidada=data["liquidada"],
            yrange=data.get("yrange"),
            desde_cero=data.get("desde_cero", False)
        )

    # CALLBACK 3 — Panel bio → recalcular curvas bio
    if panel_store_id and not panel_economico_store_id:
        @app.callback(
            Output(f"{prefijo}wg-store", "data", allow_duplicate=True),
            Input(panel_store_id, "data"),
            State(f"{prefijo}wg-store", "data"),
            prevent_initial_call=True
        )
        def recalcular_estandar(estandar_adj, store_actual):
            if not estandar_adj or not store_actual:
                return dash.no_update
            dias_std   = store_actual.get("dias_std", [])
            curvas_std = {}
            if fns_estandar:
                for nombre, fn in fns_estandar.items():
                    if fn:
                        curvas_std[nombre] = orquestador.calcular_curva_estandar(
                            fn, estandar_adj, dias_std
                        )
            if fn_estandar_factory:
                for nombre in fn_estandar_factory:
                    if nombre in store_actual.get("curvas_std", {}):
                        curvas_std[nombre] = store_actual["curvas_std"][nombre]
            return {**store_actual, "curvas_std": curvas_std}

    # CALLBACK 6 — Panel bio + panel eco → recalcular costo libra
    if panel_store_id and panel_economico_store_id:
        @app.callback(
            Output(f"{prefijo}wg-store", "data", allow_duplicate=True),
            Input(panel_store_id, "data"),
            Input(panel_economico_store_id, "data"),
            State(f"{prefijo}wg-store", "data"),
            prevent_initial_call=True
        )
        def recalcular_costo_libra(bio_data, eco_data, store_actual):
            if not store_actual:
                return dash.no_update

            dias_std = store_actual.get("dias_std", [])
            estandar = store_actual.get("estandar", {})

            # Combinar bio ajustado
            estandar_adj = {**estandar}
            if bio_data:
                estandar_adj.update({
                    "gr_dia":          bio_data.get("gr_dia",
                                       estandar.get("gr_dia")),
                    "mortalidad_dia":  bio_data.get("mortalidad_dia",
                                       estandar.get("mortalidad_dia")),
                    "fca":             bio_data.get("fca",
                                       estandar.get("fca")),
                    "peso_inicial_gr": bio_data.get("peso_inicial_gr",
                                       estandar.get("peso_inicial_gr")),
                })

            eco = eco_data or {
                "larvas_pre_m2":      estandar.get("larvas_pre_m2", 14.0),
                "costo_larva_millar": estandar.get("costo_larva_millar", 2.3),
                "precio_bal":         0.45,
                "costo_ap":           25.0
            }
            
            # Panel 1 slider costo_ap sobreescribe el del panel 2
            if bio_data and "costo_ap" in bio_data:
                eco = {**eco, "costo_ap": bio_data["costo_ap"]}

            fn = fn_recalcular or _calcular_costo_libra_std
            vals_std = fn(estandar_adj, eco, dias_std)
            curvas_std = {"Estándar": vals_std}

            return {**store_actual, "curvas_std": curvas_std}
    if panel_economico_store_id and fn_datos:
           @app.callback(
               Output(f"{prefijo}wg-store", "data", allow_duplicate=True),
               Input(panel_economico_store_id, "data"),
               State(trigger_id, "data"),
               State(f"{prefijo}wg-store", "data"),
               prevent_initial_call=True
              ) 
           def recargar_venta(eco_data, trigger, store_actual):
               if not eco_data or not trigger or not store_actual:
                   return dash.no_update
               datos = fn_datos(trigger, eco_data)
               if not datos:
                   return dash.no_update
               return {**store_actual, "piscinas": datos["piscinas"]}
        

    # CALLBACK 4 — Expandir modal
    @app.callback(
        Output(f"{prefijo}wg-modal", "is_open"),
        Input(f"{prefijo}wg-btn-expandir", "n_clicks"),
        State(f"{prefijo}wg-modal", "is_open"),
        prevent_initial_call=True
    )
    def toggle_modal(n, is_open):
        if n:
            return not is_open
        return is_open

    # CALLBACK 5 — Sincronizar modal
    @app.callback(
        Output(f"{prefijo}wg-grafica-modal", "figure"),
        Input(f"{prefijo}wg-grafica", "figure"),
        prevent_initial_call=True
    )
    def sincronizar_modal(figura):
        if not figura:
            return dash.no_update
        figura["layout"]["height"] = 500
        return figura
    