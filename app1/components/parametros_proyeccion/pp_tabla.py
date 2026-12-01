# components/parametros_proyeccion/pp_tabla.py
from dash import html
import dash_bootstrap_components as dbc


def pp_tabla_layout(prefijo=""):
    return html.Div(id=f"{prefijo}pp-tabla-container")


def pp_tabla_callbacks(app, prefijo="", orquestador=None):

    from dash import Input, Output

    @app.callback(
        Output(f"{prefijo}pp-tabla-container", "children"),
        Output(f"{prefijo}pp-store-data",      "data"),
        Input(f"{prefijo}pp-store-modo",       "data"),
        prevent_initial_call=False
    )
    def cargar_tabla(modo):
        records = orquestador.obtener_tabla() if orquestador else []
        if not records:
            return html.P("No hay parámetros registrados.",
                          className="text-muted mt-3"), []

        th = {"padding": "9px 10px", "backgroundColor": "#1a1a2e",
              "color": "white", "fontWeight": "500", "fontSize": "11px"}
        td = {"padding": "8px 10px", "fontSize": "12px",
              "borderBottom": "0.5px solid var(--color-border-tertiary)"}

        vigentes = {}
        for r in records:
            key = f"{r.get('empresa')}_{r.get('sector')}_{r.get('parametro')}"
            if key not in vigentes:
                vigentes[key] = r.get("id")

        filas = []
        for r in records:
            key  = f"{r.get('empresa')}_{r.get('sector')}_{r.get('parametro')}"
            es_v = vigentes.get(key) == r.get("id")
            ct   = "inherit" if es_v else "var(--color-text-tertiary)"

            filas.append(html.Tr([
                html.Td([
                    r.get("empresa", ""),
                    dbc.Badge("vigente", color="success",
                              className="ms-2", style={"fontSize": "10px"})
                    if es_v else ""
                ], style=td),
                html.Td(r.get("sector",       ""), style={**td, "color": ct}),
                html.Td(r.get("parametro",    ""), style={**td, "color": ct}),
                html.Td(r.get("distribucion", ""), style={**td, "color": ct}),
                html.Td(r.get("mu",           ""), style={**td, "textAlign": "right", "color": ct}),
                html.Td(r.get("sigma",        "") if r.get("sigma") is not None else "—",
                        style={**td, "textAlign": "right", "color": ct}),
                html.Td(r.get("param_extra",  "") if r.get("param_extra") is not None else "—",
                        style={**td, "textAlign": "right", "color": ct}),
                html.Td(str(r.get("fecha", ""))[:10],
                        style={**td, "textAlign": "center", "color": ct}),
                html.Td(r.get("notas", "") or "", style={**td, "color": ct}),
                html.Td([
                    dbc.Button("Editar",
                               id={"type": f"{prefijo}pp-btn-editar",
                                   "index": r.get("id")},
                               size="sm", color="link",
                               style={"fontSize": "12px",
                                      "color": "var(--color-text-info)"}),
                    dbc.Button("Borrar",
                               id={"type": f"{prefijo}pp-btn-borrar",
                                   "index": r.get("id")},
                               size="sm", color="link",
                               style={"fontSize": "12px",
                                      "color": "var(--color-text-danger)"})
                ], style={**td, "textAlign": "center"})
            ]))

        tabla = html.Div(
            html.Table([
                html.Thead(html.Tr([
                    html.Th("Empresa",      style=th),
                    html.Th("Sector",       style=th),
                    html.Th("Parámetro",    style=th),
                    html.Th("Distribución", style=th),
                    html.Th("Mu",           style={**th, "textAlign": "right"}),
                    html.Th("Sigma",        style={**th, "textAlign": "right"}),
                    html.Th("Extra",        style={**th, "textAlign": "right"}),
                    html.Th("Fecha",        style={**th, "textAlign": "center"}),
                    html.Th("Notas",        style=th),
                    html.Th("Acciones",     style={**th, "textAlign": "center"}),
                ])),
                html.Tbody(filas)
            ], style={"width": "100%", "borderCollapse": "collapse"}),
            style={"border": "0.5px solid var(--color-border-tertiary)",
                   "borderRadius": "8px", "overflowX": "auto"}
        )
        return tabla, records