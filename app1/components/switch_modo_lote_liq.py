# components/switch_modo_lote_liq.py
from dash import html, Input, Output
import dash_bootstrap_components as dbc


def switch_modo_lote_liq_layout():
    return html.Div([
        dbc.Switch(
            id="costos-switch-lote-liq",
            label="Modo Lotes Liquidados",
            value=False,
            style={"fontSize": "12px"}
        )
    ], style={"display": "flex", "alignItems": "center"})


def switch_modo_lote_liq_callbacks(app):

   @app.callback(
        Output("costos-btn-guardar-bd", "disabled"),
        Output("lote-liq-btn-guardar", "disabled"),  # ← sin -bd
        Input("costos-switch-lote-liq", "value"),
        prevent_initial_call=False
    )
   def switch_modo(switch):
       if switch:
           return True, False 
       else:
           return False, True   # semanales ON, lotes liq OFF