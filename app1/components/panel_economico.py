# components/panel_economico.py
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
import dash


def panel_economico_layout(prefijo=""):
    return html.Div([
        # Header
        html.Div([
            html.Span("Parámetros económicos",
                      style={"fontSize": "12px", "fontWeight": "500"}),
            html.Span("Toma datos de BD — ajusta para simular",
                      style={"fontSize": "10px",
                             "color": "var(--color-text-tertiary)",
                             "display": "block"})
        ], style={"borderLeft": "3px solid #185FA5", "borderRadius": "0",
                  "paddingLeft": "8px", "marginBottom": "12px"}),
                  
        html.Div([
            html.Span("Tipo camarón", style={"fontSize": "11px",
                        "color": "var(--color-text-secondary)"}),
            dcc.Dropdown(
                id=f"{prefijo}pe2-drop-tipo",
                options=[
                    {"label": "Entero (k=0.05)", "value": "entero"},
                    {"label": "Cola (k=0.35)", "value": "cola"}
                ],
                value="entero",
                clearable=False,
                style={"fontSize": "12px", "marginBottom": "8px"}
             )
        ], style={"marginBottom": "8px"}),

        # Precio balanceado — dropdown por proveedor
        html.Div([
            html.Div([
                html.Span("Precio balanceado $/lb",
                          style={"fontSize": "11px",
                                 "color": "var(--color-text-secondary)"}),
                html.Span("", id=f"{prefijo}pe2-val-precio-bal",
                          style={"fontSize": "11px", "fontWeight": "500",
                                 "color": "#185FA5"})
            ], style={"display": "flex", "justifyContent": "space-between"}),
            dcc.Dropdown(id=f"{prefijo}pe2-drop-precio-bal",
                         options=[], value=None,
                         placeholder="Selecciona proveedor...",
                         clearable=False,
                         style={"fontSize": "12px", "marginBottom": "8px"})
        ], style={"marginBottom": "8px"}),

        # Larvas pre m2
        _input_row(prefijo, "larvas-pre", "Larvas pre m²", 14.0),

        # Costo larva millar
        _input_row(prefijo, "costo-larva", "Costo larva/millar", 2.3),

        # Costo AP
        #_input_row(prefijo, "costo-ap", "Costo AP", 25.0),

        # Stores
        dcc.Store(id=f"{prefijo}pe2-store-economico"),
        
        dcc.Store(id=f"{prefijo}pe2-store-hectareas"),

    ], style={"background": "var(--color-background-primary)",
              "border": "0.5px solid var(--color-border-tertiary)",
              "borderRadius": "var(--border-radius-lg)",
              "padding": "12px 14px",
              "marginTop": "8px"})


def _input_row(prefijo, input_id, label, valor):
    return html.Div([
        html.Div([
            html.Span(label, style={"fontSize": "11px",
                      "color": "var(--color-text-secondary)"}),
        ], style={"marginBottom": "3px"}),
        dbc.Input(
            id=f"{prefijo}pe2-input-{input_id}",
            type="number", value=valor, step=0.01,
            style={"fontSize": "12px", "marginBottom": "8px"}
        )
    ], style={"marginBottom": "6px"})


def panel_economico_callbacks(app, prefijo="", trigger_id=None,
                               orquestador=None):

    # CALLBACK 1 — Trigger → cargar valores de BD
    @app.callback(
        Output(f"{prefijo}pe2-drop-precio-bal", "options"),
        Output(f"{prefijo}pe2-drop-precio-bal", "value"),
        Output(f"{prefijo}pe2-input-larvas-pre", "value"),
        Output(f"{prefijo}pe2-input-costo-larva", "value"),
        Output(f"{prefijo}pe2-store-hectareas", "data"),
        #Output(f"{prefijo}pe2-input-costo-ap", "value"),
        Input(trigger_id, "data"),
        prevent_initial_call=True
    )
    def cargar_economico(trigger):
        if not trigger:
            return [], None, 14.0, 2.3, 25.0

        # Precio balanceado — lista de proveedores
        precios_bal = orquestador.orq_precio_bal.obtener_tabla()
        opciones_bal = [
            {"label": f"{r.get('proveedor', 'Sin nombre')} — ${r.get('precio_lb', 0)}",
             "value": float(r.get("precio_lb", 0))}
            for r in precios_bal
        ]
        valor_bal = float(precios_bal[0].get("precio_lb", 0.45)) if precios_bal else 0.45

        # CAP por empresa/sector
        #cap_rec = orquestador.orq_costo_ap.obtener_vigente_empresa_sector(
            #trigger["empresa"], trigger["sector"]
        #)
        #cap = float(cap_rec.get("costo_ap", 25.0)) if cap_rec else 25.0

        # Estándar curva
        estandar = orquestador.obtener_estandar_vigente()
        larvas_pre = float(estandar.get("larvas_pre_m2", 14.0)) if estandar else 14.0
        costo_larva = float(estandar.get("costo_larva_millar", 2.3)) if estandar else 2.3
        
        hectareas = orquestador.obtener_hectareas(
            trigger["empresa"], trigger["sector"],
            trigger["corrida"], trigger["piscinas"]
            )

        return opciones_bal, valor_bal, larvas_pre, costo_larva, hectareas#, cap

    # CALLBACK 2 — Cualquier cambio → actualizar store económico
    @app.callback(
        Output(f"{prefijo}pe2-store-economico", "data"),
        Input(f"{prefijo}pe2-drop-precio-bal", "value"),
        Input(f"{prefijo}pe2-input-larvas-pre", "value"),
        Input(f"{prefijo}pe2-input-costo-larva", "value"),
        State(f"{prefijo}pe2-store-hectareas", "data"),
        Input(f"{prefijo}pe2-drop-tipo", "value"),
        #Input(f"{prefijo}pe2-input-costo-ap", "value"),
        prevent_initial_call=True
    )
    def actualizar_store(precio_bal, larvas_pre, costo_larva, hectareas,tipo):#, costo_ap
        if any(v is None for v in [precio_bal, larvas_pre, costo_larva]):#, costo_ap
            return dash.no_update
        return {
            "precio_bal": float(precio_bal),
            "larvas_pre_m2": float(larvas_pre),
            "costo_larva_millar": float(costo_larva),
            "hectareas": float(hectareas) if hectareas else 1.0,
            "tipo": tipo
            #"costo_ap": float(costo_ap)
        }