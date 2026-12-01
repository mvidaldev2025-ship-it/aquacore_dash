# components/proyecciones/panel_eco_proy.py
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
import dash


def panel_eco_proy_layout(prefijo=""):
    return html.Div([
        html.Div([
            html.Span("Parámetros económicos",
                      style={"fontSize": "12px", "fontWeight": "500",
                             "borderLeft": "3px solid #1D9E75",
                             "paddingLeft": "8px"}),
        ], style={"marginBottom": "10px"}),

        # Tipo venta
        html.Div([
            html.Label("Tipo venta", style={"fontSize": "11px",
                       "color": "var(--color-text-secondary)",
                       "marginBottom": "3px"}),
            dcc.Dropdown(id=f"{prefijo}proy-eco-tipo",
                         options=[
                             {"label": "Entero", "value": "entero"},
                             {"label": "Cola",   "value": "cola"}
                         ],
                         value="entero",
                         clearable=False,
                         style={"fontSize": "12px"})
        ], style={"marginBottom": "8px"}),

        # Proveedor balanceado
        html.Div([
            html.Label("Precio balanceado", style={"fontSize": "11px",
                       "color": "var(--color-text-secondary)",
                       "marginBottom": "3px"}),
            dcc.Dropdown(id=f"{prefijo}proy-eco-proveedor",
                         options=[],
                         value=None,
                         placeholder="Proveedor...",
                         style={"fontSize": "12px"})
        ], style={"marginBottom": "8px"}),

        # Costo AP
        html.Div([
            html.Label("Costo AP ($/Ha/día)", style={"fontSize": "11px",
                       "color": "var(--color-text-secondary)",
                       "marginBottom": "3px"}),
            dbc.Input(id=f"{prefijo}proy-eco-cap",
                      type="number", value=25.0,
                      step=0.5, size="sm")
        ], style={"marginBottom": "8px"}),

        dcc.Store(id=f"{prefijo}proy-eco-store"),

    ], style={"background": "var(--color-background-primary)",
              "border": "0.5px solid var(--color-border-tertiary)",
              "borderRadius": "var(--border-radius-lg)",
              "padding": "12px 14px"})


def panel_eco_proy_callbacks(app, prefijo="", orquestador=None):

    # Cargar proveedores al iniciar
    @app.callback(
        Output(f"{prefijo}proy-eco-proveedor", "options"),
        Output(f"{prefijo}proy-eco-proveedor", "value"),
        Input(f"{prefijo}proy-eco-proveedor", "id"),
        prevent_initial_call=False
    )
    def cargar_proveedores(_):
        if not orquestador:
            return [], None
        try:
            records = orquestador.orq_precio_bal.obtener_tabla()
            opciones = [{"label": f"{r.get('proveedor')} — ${r.get('precio_lb')}",
                         "value": r.get("proveedor")}
                        for r in records]
            val = opciones[0]["value"] if opciones else None
            return opciones, val
        except Exception as e:
            print(f"[panel_eco_proy] Error cargar_proveedores: {e}")
            return [], None

    # Cargar CAP desde BD cuando llega el trigger
    @app.callback(
        Output(f"{prefijo}proy-eco-cap", "value"),
        Input(f"{prefijo}proy-trigger", "data"),
        prevent_initial_call=True
    )
    def cargar_cap(trigger):
        if not trigger or not orquestador:
            return 25.0
        try:
            cap_rec = orquestador.orq_costo_ap.obtener_vigente_empresa_sector(
                trigger["empresa"], trigger["sector"]
            )
            return float(cap_rec.get("costo_ap", 25.0)) if cap_rec else 25.0
        except Exception as e:
            print(f"[panel_eco_proy] Error cargar_cap: {e}")
            return 25.0

    # Guardar store económico
    @app.callback(
        Output(f"{prefijo}proy-eco-store", "data"),
        Input(f"{prefijo}proy-eco-tipo", "value"),
        Input(f"{prefijo}proy-eco-proveedor", "value"),
        Input(f"{prefijo}proy-eco-cap", "value"),
        prevent_initial_call=False
    )
    def actualizar_store(tipo, proveedor, cap):
        return {
            "tipo":      tipo,
            "proveedor": proveedor,
            "cap":       cap
        }