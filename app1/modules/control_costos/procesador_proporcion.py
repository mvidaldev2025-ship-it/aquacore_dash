# modules/control_costos/procesador_proporcion.py
from modules.control_costos.etl_proporcion import EtlProporcion
from dash import html


class ProcesadorProporcion:

    def __init__(self, registro):
        self.registro = registro
        self.etl = EtlProporcion()
        self.tabla = None

    def procesar(self):
        filas = self.etl.construir_filas(self.registro)
        
        if not filas:
            self.tabla = html.P("No hay datos de costos.")
            return self

        filas_html = []
        for i, fila in enumerate(filas):
            tipo = fila["tipo"]
            if tipo == "detalle":
                bg = "white" if i % 2 == 0 else "#fafafa"
                bold = "400"
                indent = "20px"
            elif tipo == "subtotal":
                bg = "#FCE4D6"
                bold = "700"
                indent = "12px"
            else:
                bg = "#FFF2CC"
                bold = "700"
                indent = "12px"

            filas_html.append(html.Tr([
                html.Td(fila["item"], style={"padding": "7px 12px", "paddingLeft": indent,
                        "borderBottom": "0.5px solid #eee", "fontWeight": bold, "color": "#1a1a2e",
                        "backgroundColor": bg, "fontSize": "12px"}),
                html.Td(f"{fila['valor']:,.2f}", style={"padding": "7px 12px", "textAlign": "right",
                        "borderBottom": "0.5px solid #eee", "fontWeight": bold, "color": "#1a1a2e",
                        "backgroundColor": bg, "fontSize": "12px"}),
                html.Td(f"{fila['proporcion']:.2f}%", style={"padding": "7px 12px", "textAlign": "right",
                        "borderBottom": "0.5px solid #eee", "fontWeight": bold, "color": "#1a1a2e",
                        "backgroundColor": bg, "fontSize": "12px"}),
                html.Td(f"{fila['usd_lb']:.2f}", style={"padding": "7px 12px", "textAlign": "right",
                        "borderBottom": "0.5px solid #eee", "fontWeight": bold, "color": "#1a1a2e",
                        "backgroundColor": bg, "fontSize": "12px"}),
                html.Td(f"{fila['ha_dia']:.2f}", style={"padding": "7px 12px", "textAlign": "right",
                        "borderBottom": "0.5px solid #eee", "fontWeight": bold, "color": "#1a1a2e",
                        "backgroundColor": bg, "fontSize": "12px"}),
            ]))

        self.tabla = html.Div([
            html.P("Proporcion de costos", style={
                "fontSize": "13px", "fontWeight": "500", "color": "#444",
                "marginBottom": "10px", "borderLeft": "3px solid #378ADD",
                "paddingLeft": "8px"
            }),
            html.Table([
                html.Thead(html.Tr([
                    html.Th("Item", style={"padding": "10px 12px", "backgroundColor": "#1a1a2e",
                                           "color": "white", "fontWeight": "500",
                                           "fontSize": "12px", "textAlign": "left"}),
                    html.Th("Costo", style={"padding": "10px 12px", "backgroundColor": "#1a1a2e",
                                            "color": "white", "fontWeight": "500",
                                            "fontSize": "12px", "textAlign": "right"}),
                    html.Th("Proporcion", style={"padding": "10px 12px", "backgroundColor": "#1a1a2e",
                                                 "color": "white", "fontWeight": "500",
                                                 "fontSize": "12px", "textAlign": "right"}),
                    html.Th("USD / Lb", style={"padding": "10px 12px", "backgroundColor": "#1a1a2e",
                                               "color": "white", "fontWeight": "500",
                                               "fontSize": "12px", "textAlign": "right"}),
                    html.Th("Costo/H*D", style={"padding": "10px 12px", "backgroundColor": "#1a1a2e",
                                               "color": "white", "fontWeight": "500",
                                               "fontSize": "12px", "textAlign": "right"}),
                ])),
                html.Tbody(filas_html)
            ], style={"width": "100%", "borderCollapse": "collapse",
                      "border": "0.5px solid #ddd", "borderRadius": "10px",
                      "overflow": "hidden"})
        ], style={"maxWidth": "600px"})
        return self