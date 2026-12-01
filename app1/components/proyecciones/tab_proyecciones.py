# components/proyecciones/tab_proyecciones.py
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
import dash

from components.proyecciones.filtros_proyecciones import filtros_proyecciones_layout
from components.proyecciones.widget_grafica_proyeccion import widget_grafica_proyeccion_layout
from components.proyecciones.panel_resumen_proy import panel_resumen_proy_layout
from components.proyecciones.panel_dias_proy import panel_dias_proy_layout
from components.proyecciones.panel_bio_proy import panel_bio_proy_layout
from components.proyecciones.panel_eco_proy import panel_eco_proy_layout
from components.proyecciones.tabla_proyeccion import tabla_proyeccion_layout
from components.proyecciones.panel_consola_proy import panel_consola_proy_layout
from components.proyecciones.panel_proy_params import panel_proy_params_layout

NU = dash.no_update

def tab_proyecciones_layout(prefijo=""):
    return dbc.Container([

        html.Div(filtros_proyecciones_layout(prefijo), className="mt-3"),

        dcc.Store(id=f"{prefijo}proy-store-reales"),
        dcc.Store(id=f"{prefijo}proy-store-proyeccion"),
        dcc.Store(id=f"{prefijo}proy-store-estadisticos"),

        dbc.Row([
            dbc.Col([
                html.Div(widget_grafica_proyeccion_layout(
                    prefijo=f"{prefijo}proy-cl-",
                    titulo="Precio vs costo libra"
                ), className="mb-3"),
                html.Div(widget_grafica_proyeccion_layout(
                    prefijo=f"{prefijo}proy-ct-",
                    titulo="Venta total vs costo total"
                ), className="mb-3"),
                html.Div(tabla_proyeccion_layout(prefijo)),
                html.Div(panel_consola_proy_layout(prefijo))
            ], width=9),

            dbc.Col([
                panel_resumen_proy_layout(prefijo),
                html.Div(style={"height": "10px"}),
                panel_dias_proy_layout(prefijo),
                html.Div(style={"height": "10px"}),
                panel_bio_proy_layout(prefijo),
                html.Div(style={"height": "10px"}),
                panel_eco_proy_layout(prefijo),
                html.Div(style={"height": "10px"}),
                panel_proy_params_layout(prefijo),
            ], width=3),

        ], className="mt-3"),

    ], fluid=True)


def tab_proyecciones_callbacks(app, prefijo="", orquestador=None):

    # CALLBACK 1 — Cargar datos reales al consultar
    @app.callback(
        Output(f"{prefijo}proy-store-reales", "data"),
        Output(f"{prefijo}proy-bio-store-estimados", "data"),
        Output(f"{prefijo}proy-store-proyeccion", "data"),
        Output(f"{prefijo}proy-store-estadisticos", "data"),
        Input(f"{prefijo}proy-trigger", "data"),
        prevent_initial_call=True
    )
    def cargar_datos(trigger):
        if not trigger or not orquestador:
            return [], {}, [], {}
        reales = orquestador.obtener_datos_reales(
            trigger["empresa"], trigger["sector"],
            trigger["corrida"], trigger["piscina"],
            "entero"
        )
        if not reales:
            return [], {}, [], {}
        records = orquestador.procesador.etl.obtener_datos_piscina(
            trigger["empresa"], trigger["sector"],
            trigger["corrida"], trigger["piscina"]
        )
        estimados = orquestador.estimar_parametros(records)
        return reales, estimados, [], {}

    # CALLBACK 2 — Recalcular reales con overrides bio
    @app.callback(
        Output(f"{prefijo}proy-store-reales", "data", allow_duplicate=True),
        Input(f"{prefijo}proy-bio-gr", "value"),
        Input(f"{prefijo}proy-bio-mort", "value"),
        State(f"{prefijo}proy-trigger", "data"),
        prevent_initial_call=True
    )
    def recalcular_reales(gr_dia, mortalidad, trigger):
        if not trigger or not orquestador:
            return dash.no_update
        return orquestador.obtener_datos_reales(
            trigger["empresa"], trigger["sector"],
            trigger["corrida"], trigger["piscina"],
            "entero",
            gr_dia_override=gr_dia,
            mortalidad_override=mortalidad
        )

    # CALLBACK 3 — Calcular proyeccion con boton Proyectar
    @app.callback(
        Output(f"{prefijo}proy-store-proyeccion", "data", allow_duplicate=True),
        Output(f"{prefijo}proy-store-estadisticos", "data", allow_duplicate=True),
        Output(f"{prefijo}proy-pp-gr", "value", allow_duplicate=True),
        Output(f"{prefijo}proy-pp-mort", "value", allow_duplicate=True),
        Output(f"{prefijo}proy-pp-fca", "value", allow_duplicate=True),
        Output(f"{prefijo}proy-pp-pbal", "value", allow_duplicate=True),
        Output(f"{prefijo}proy-pp-cap", "value", allow_duplicate=True),
        Output(f"{prefijo}proy-pp-tipo", "value", allow_duplicate=True),
        Input(f"{prefijo}proy-btn-proyectar", "n_clicks"),
        State(f"{prefijo}proy-trigger", "data"),
        State(f"{prefijo}proy-dia-1", "value"),
        State(f"{prefijo}proy-dia-2", "value"),
        State(f"{prefijo}proy-dia-3", "value"),
        State(f"{prefijo}proy-bio-gr", "value"),
        State(f"{prefijo}proy-bio-mort", "value"),
        State(f"{prefijo}proy-eco-store", "data"),
        prevent_initial_call=True
    )
    def calcular_proyeccion(n, trigger, dia1, dia2, dia3, gr, mort, eco):
        if not n or not trigger or not orquestador:
            return NU, NU, NU, NU, NU, NU, NU, NU
        tipo = (eco or {}).get("tipo", "entero")
        reales = orquestador.obtener_datos_reales(
            trigger["empresa"], trigger["sector"],
            trigger["corrida"], trigger["piscina"], tipo
        )
        ultimo_dia = reales[-1].get("dia", 0) if reales else 0
        dias = sorted([ultimo_dia + d for d in [dia1, dia2, dia3] if d])
        if not dias:
            return NU, NU, NU, NU, NU, NU, NU, NU
        proyeccion = orquestador.calcular_proyeccion(
            empresa=trigger["empresa"],
            sector=trigger["sector"],
            corrida=trigger["corrida"],
            piscina=trigger["piscina"],
            dias_proyectar=dias,
            tipo=tipo,
            gr_dia_override=None,
            mortalidad_override=None,
            eco=eco
        )
        estadisticos = orquestador.obtener_estadisticos(
            trigger["empresa"], trigger["sector"],
            trigger["corrida"], trigger["piscina"]
        )
        gr_usado   = estadisticos.get("gr_dia", {}).get("valor", 0.29)
        mort_usado = estadisticos.get("mortalidad", {}).get("valor", 0.32)
        cap_usado  = estadisticos.get("cap", {}).get("valor", 2.30)
        fca_usado  = 1.5
        proveedor  = (eco or {}).get("proveedor")
        pbal_usado = orquestador.obtener_precio_bal(proveedor)
        tipo_usado = (eco or {}).get("tipo", "entero")

        return proyeccion, estadisticos, gr_usado, mort_usado, fca_usado, pbal_usado, cap_usado, tipo_usado
    
    # CALLBACK 4 — Recalcular sensibilidad con boton
    @app.callback(
        Output(f"{prefijo}proy-store-proyeccion", "data", allow_duplicate=True),
        Input(f"{prefijo}proy-pp-btn-recalcular", "n_clicks"),
        State(f"{prefijo}proy-trigger", "data"),
        State(f"{prefijo}proy-dia-1", "value"),
        State(f"{prefijo}proy-dia-2", "value"),
        State(f"{prefijo}proy-dia-3", "value"),
        State(f"{prefijo}proy-pp-gr", "value"),
        State(f"{prefijo}proy-pp-mort", "value"),
        State(f"{prefijo}proy-pp-fca", "value"),
        State(f"{prefijo}proy-pp-pbal", "value"),
        State(f"{prefijo}proy-pp-cap", "value"),
        State(f"{prefijo}proy-pp-tipo", "value"),
        State(f"{prefijo}proy-store-estadisticos", "data"),
        State(f"{prefijo}proy-store-proyeccion", "data"),
        prevent_initial_call=True
    )
    def recalcular_sensibilidad(n, trigger, dia1, dia2, dia3,
                                gr, mort, fca, pbal, cap, tipo,
                                estadisticos, store_actual):
        if not n or not trigger or not orquestador:
            return dash.no_update
        if not estadisticos:
            return dash.no_update

        try:
            records = orquestador.procesador.etl.obtener_datos_piscina(
                trigger["empresa"], trigger["sector"],
                trigger["corrida"], trigger["piscina"]
            )
            if not records:
                return dash.no_update

            precios = orquestador.orq_precios_camaron.obtener_todos()
            factor  = orquestador.procesador.etl.obtener_factor_correccion(
                trigger["empresa"], trigger["sector"]
            )
            reales = orquestador.obtener_datos_reales(
                trigger["empresa"], trigger["sector"],
                trigger["corrida"], trigger["piscina"], tipo
            )
            if not reales:
                return dash.no_update

            ultimo_real = reales[-1]
            ultimo_r    = records[-1]
            ultimo_real["EDAD (EN PISCINA)"]   = ultimo_real.get("dia")
            ultimo_real["larvas_act"]          = orquestador.procesador.etl.safe_float(
                ultimo_r.get("LARVAS (ACTUALES)"))
            ultimo_real["hectareas"]           = orquestador.procesador.etl.safe_float(
                ultimo_r.get("HECTAREAJE"))
            ultimo_real["venta_pesca"]         = orquestador.procesador.etl.safe_float(
                ultimo_r.get("VENTA PESCA"))
            ultimo_real["venta_raleo"]         = orquestador.procesador.etl.safe_float(
                ultimo_r.get("VENTA RALEO"))
            ultimo_real["venta_proyectada"]    = orquestador.procesador.etl.safe_float(
                ultimo_r.get("VENTA PROYECTADA"))
            ultimo_real["larvas_transferidas"] = orquestador.procesador.etl.safe_float(
                ultimo_r.get("LARVAS (TRANSFERIDAS)"))
            ultimo_real["larvas_cosechadas"]   = orquestador.procesador.etl.safe_float(
                ultimo_r.get("SOBREVIVENCIA (LOTE)|LV COSECHA"))

            ultimo_dia = ultimo_real.get("dia", 0)
            dias = sorted([ultimo_dia + d for d in [dia1, dia2, dia3] if d])
            if not dias:
                return dash.no_update

            resultado = []
            for dia in dias:
                punto = orquestador.procesador.modelos.proyectar_punto(
                    ultimo=ultimo_real,
                    dias_futuro=dia,
                    gr_dia=gr,
                    mortalidad_pct=mort,
                    precio_bal=pbal,
                    cap=cap,
                    factor=factor,
                    tipo=tipo,
                    precios=precios,
                    etl=orquestador.procesador.etl,
                    fca_override=fca
                )
                if punto:
                    punto["sensibilidad"] = True
                    resultado.append(punto)

            # Mantener puntos del modelo y reemplazar solo los de sensibilidad
            modelo = [p for p in (store_actual or []) if not p.get("sensibilidad")]
            return modelo + resultado

        except Exception as e:
            print(f"[CALLBACK 4] Error recalcular_sensibilidad: {e}")
            return dash.no_update
    
    