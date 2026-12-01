# modules/control_costos/orquestador_analisis_costos.py
from dash import html
from modules.control_costos.procesador_analisis_costos import ProcesadorAnalisisCostos
from modules.control_costos.diccionarios_costos import mapa_nombres_estandares


class OrquestadorAnalisisCostos:

    def obtener_empresas(self):
        procesador = ProcesadorAnalisisCostos()
        procesador.procesar()
        print(f"[ORQUESTADOR ANALISIS] empresas: {procesador.empresas}")
        return [{"label": e, "value": e} for e in procesador.empresas]

    def obtener_sectores(self, empresa):
        procesador = ProcesadorAnalisisCostos(empresa=empresa)
        procesador.procesar()
        return [{"label": s, "value": s} for s in procesador.sectores]

    def obtener_fechas_corte(self, empresa, sector):
        procesador = ProcesadorAnalisisCostos(empresa=empresa, sector=sector)
        procesador.procesar()
        return [{"label": f, "value": f} for f in procesador.fechas_corte]

    def obtener_corridas(self, empresa, sector, fecha_corte):
        procesador = ProcesadorAnalisisCostos(
            empresa=empresa, sector=sector, fecha_corte=fecha_corte
        )
        procesador.procesar()
        return [{"label": c, "value": c} for c in procesador.corridas]

    def obtener_piscinas(self, empresa, sector, fecha_corte, corrida):
        procesador = ProcesadorAnalisisCostos(
            empresa=empresa, sector=sector,
            fecha_corte=fecha_corte, corrida=corrida
        )
        procesador.procesar()
        return [{"label": p, "value": p} for p in procesador.piscinas]

    def consultar(self, empresa, sector, fecha_corte, corrida, piscina):
        procesador = ProcesadorAnalisisCostos(
            empresa=empresa, sector=sector,
            fecha_corte=fecha_corte, corrida=corrida,
            piscina=piscina
        )
        procesador.procesar()
        return procesador.registro, procesador.estandares

    def es_precria(self, registro):
        """
        Detecta si la piscina es pre-cría:
        tiene LARVAS (INICIAL LOTE) con valor y
        LARVAS (TRANSFERIDAS) vacío/None.
        """
        larvas_inicial = registro.get("LARVAS (INICIAL LOTE)")
        larvas_trans = registro.get("LARVAS (TRANSFERIDAS)")
        return bool(larvas_inicial) and not bool(larvas_trans)

    def construir_cards(self, registro, estandares):
        """
        Construye las cards de comparativa vs estándar.
        """
        if self.es_precria(registro):
            return html.Div([
                html.P("Pre-cría — no aplica comparativa de estándares.",
                       style={"color": "var(--color-text-secondary)",
                              "fontSize": "13px", "fontStyle": "italic"})
            ])

        def hex_color(estado):
            if estado == "verde":
                return "#639922", "#27500A"
            elif estado == "naranja":
                return "#EF9F27", "#633806"
            else:
                return "#E24B4A", "#791F1F"

        def evaluar(nombre_est, valor_real):
            try:
                v = float(valor_real)
                if nombre_est == "DIAS ENGORDE":
                    if v <= 77: return "verde"
                    elif v <= 87: return "naranja"
                    else: return "rojo"
                elif nombre_est == "FCA":
                    if v < 1.30: return "verde"
                    elif v <= 1.40: return "naranja"
                    else: return "rojo"
                elif nombre_est == "GR DIA":
                    if v > 0.30: return "verde"
                    elif v >= 0.26: return "naranja"
                    else: return "rojo"
                elif nombre_est == "SOBREVIVENCIA ENGORDE":
                    v_pct = v * 100
                    if v_pct > 75: return "verde"
                    elif v_pct >= 65: return "naranja"
                    else: return "rojo"
                elif nombre_est == "MORTALIDAD DIA":
                    v_pct = v * 100
                    if v_pct < 0.32: return "verde"
                    elif v_pct <= 0.45: return "naranja"
                    else: return "rojo"
                elif nombre_est == "COSTO LIBRA DIRECTO":
                    if v <= 0.80: return "verde"
                    elif v <= 0.90: return "naranja"
                    else: return "rojo"
                elif nombre_est == "COSTO LIBRA":
                    if v <= 1.10: return "verde"
                    elif v <= 1.20: return "naranja"
                    else: return "rojo"
                return "verde"
            except:
                return "verde"

        # Calcular mortalidad diaria
        try:
            sob_trans = float(registro.get("SOBREVIVENCIA (TRANSFERIDA)") or 0)
            dias = float(registro.get("EDAD (EN PISCINA)") or 1)
            mortalidad = (1 - sob_trans) / dias if dias > 0 else 0
            registro["MORTALIDAD DIARIA"] = mortalidad
        except:
            registro["MORTALIDAD DIARIA"] = None

        cards = []
        for col_real, nombre_est in mapa_nombres_estandares.items():
            if nombre_est not in estandares:
                continue

            est = estandares[nombre_est]
            valor_real = registro.get(col_real)
            if valor_real is None:
                continue
            estado = evaluar(nombre_est, valor_real)
            barra, texto = hex_color(estado)

            # Formatear valor
            try:
                v = float(valor_real)
                if "SOBREVIVENCIA" in col_real or "MORTALIDAD" in col_real:
                    valor_fmt = f"{v*100:.2f}%" if col_real != "MORTALIDAD DIARIA" else f"{v*100:.3f}%"
                else:
                    valor_fmt = f"{v:,.2f}"
            except:
                valor_fmt = str(valor_real)

            # Formatear estándar
            try:
                ve = float(est["valor"])
                if "SOBREVIVENCIA" in nombre_est:
                    est_fmt = f"{ve*100:.2f}%"
                elif "MORTALIDAD" in nombre_est:
                    est_fmt = f"{ve:.2f}%"
                else:
                    est_fmt = f"{ve:,.2f}"
            except:
                est_fmt = str(est["valor"])

            cards.append(
                html.Div([
                    html.Div(style={"height": "3px",
                                    "backgroundColor": barra,
                                    "borderRadius": "0"}),
                    html.Div([
                        html.P(nombre_est, style={
                            "fontSize": "11px",
                            "color": "var(--color-text-secondary)",
                            "margin": "0 0 4px",
                            "fontWeight": "500"
                        }),
                        html.P(valor_fmt, style={
                            "fontSize": "20px",
                            "fontWeight": "500",
                            "color": texto,
                            "margin": "0 0 2px"
                        }),
                        html.P(f"Est {est['direccion']} {est_fmt}", style={
                            "fontSize": "10px",
                            "color": "var(--color-text-tertiary)",
                            "margin": "0"
                        }),
                        html.P(
                            f"Gr actual: {float(registro.get('GRAMOS PROMEDIO', 0)):,.2f}"
                           if nombre_est == "GR DIA" else "",
                           style={
                               "fontSize": "10px",
                                "color": "var(--color-text-secondary)",
                                "margin": "2px 0 0",
                                "fontWeight": "500"
                                }
                           ) if nombre_est == "GR DIA" else html.Span()
                        ], style={"padding": "10px 12px"})

                ], style={
                    "background": "var(--color-background-primary)",
                    "border": "0.5px solid var(--color-border-tertiary)",
                    "borderRadius": "var(--border-radius-lg)",
                    "overflow": "hidden"
                })
            )

        if not cards:
            return html.P("No hay estándares configurados para este sector.",
                          style={"color": "var(--color-text-secondary)",
                                 "fontSize": "13px"})
        
        obs = str(registro.get("OBSERVACIONES", "") or "").upper()
        if obs == "PESCA":
            estado_label = "LIQUIDADA"
            color_estado = "#639922"
            bg_estado = "#EAF3DE"
        elif obs=="LIQUIDADA":
            estado_label="LIQUIDADA"
            color_estado="#639922"
            bg_estado = "#EAF3DE"
        elif obs == "RALEO":
            estado_label = "RALEO"
            color_estado = "#EF9F27"
            bg_estado = "#FAEEDA"
        else:
            estado_label = "EN PROCESO"
            color_estado = "#378ADD"
            bg_estado = "#E6F1FB"

        return html.Div([
            html.Div(estado_label, style={
                "display": "inline-block",
                "fontSize": "11px",
                "fontWeight": "500",
                "color": color_estado,
                "backgroundColor": bg_estado,
                "padding": "3px 10px",
                "borderRadius": "var(--border-radius-md)",
                "marginBottom": "10px"
            }),
            html.Div(cards, style={
                "display": "grid",
                "gridTemplateColumns": "repeat(auto-fit, minmax(120px, 1fr))",
                "gap": "10px",
                "marginBottom": "1rem"
            }),
            html.Div([
                html.Span([
                    html.Span(style={"width": "12px", "height": "3px",
                                     "background": "#639922", "borderRadius": "2px",
                                     "display": "inline-block", "marginRight": "5px"}),
                    "Cumple"
                ], style={"display": "flex", "alignItems": "center",
                          "gap": "5px", "fontSize": "11px",
                          "color": "var(--color-text-secondary)"}),
                html.Span([
                    html.Span(style={"width": "12px", "height": "3px",
                                     "background": "#EF9F27", "borderRadius": "2px",
                                     "display": "inline-block", "marginRight": "5px"}),
                    "Cerca del límite"
                ], style={"display": "flex", "alignItems": "center",
                          "gap": "5px", "fontSize": "11px",
                          "color": "var(--color-text-secondary)"}),
                html.Span([
                    html.Span(style={"width": "12px", "height": "3px",
                                     "background": "#E24B4A", "borderRadius": "2px",
                                     "display": "inline-block", "marginRight": "5px"}),
                    "No cumple"
                ], style={"display": "flex", "alignItems": "center",
                          "gap": "5px", "fontSize": "11px",
                          "color": "var(--color-text-secondary)"}),
            ], style={"display": "flex", "gap": "16px"})
        ])
                          
    def construir_proporcion(self, registro):
        from modules.control_costos.procesador_proporcion import ProcesadorProporcion
        procesador = ProcesadorProporcion(registro)
        procesador.procesar()
        return procesador.tabla
                          
                          
                          
                          
                          