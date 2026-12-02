# components/proyecciones/widget_grafica_proyeccion.py
import plotly.graph_objects as go
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
import dash


def widget_grafica_proyeccion_layout(prefijo="", titulo=""):
    return html.Div([
        html.Div([
            html.Span(titulo, style={"fontSize": "13px", "fontWeight": "500",
                                     "color": "var(--color-text-primary)"}),
            dbc.Button(html.I(className="fas fa-expand"),
                       id=f"{prefijo}wgp-btn-expandir",
                       size="sm", color="link",
                       style={"fontSize": "12px",
                              "color": "var(--color-text-tertiary)",
                              "padding": "2px 6px"})
        ], style={"display": "flex", "alignItems": "center",
                  "justifyContent": "space-between",
                  "marginBottom": "4px"}),

        dcc.Graph(
            id=f"{prefijo}wgp-grafica",
            config={"displayModeBar": False},
            style={"height": "280px"},
            figure=_figura_vacia()
        ),

        dbc.Modal([
            dbc.ModalHeader(html.H5(titulo)),
            dbc.ModalBody(
                dcc.Graph(
                    id=f"{prefijo}wgp-grafica-modal",
                    config={"displayModeBar": False},
                    style={"height": "500px"},
                    figure=_figura_vacia()
                )
            )
        ], id=f"{prefijo}wgp-modal", is_open=False, size="xl"),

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
                   title="Días", color="white"),
        yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.08)",
                   showline=True, linewidth=1, linecolor="rgba(255,255,255,0.2)", mirror=True,
                   color="white"),
        legend=dict(orientation="h", yanchor="bottom", y=-0.35,
                    xanchor="left", x=0, font=dict(size=11, color="#ffffff")),
        showlegend=True
    )
    return fig


COLORES       = ["#378ADD", "#E24B4A", "#1D9E75", "#BA7517", "#7F77DD", "#D85A30"]
COLORES_SENSI = ["#1D9E75", "#BA7517", "#7F77DD", "#D85A30"]


def widget_grafica_proyeccion_callbacks(app, prefijo="",
                                         store_id: str = None,
                                         store_proy_id: str = None,
                                         col_x: str = "dia",
                                         cols_y: dict = None):
    @app.callback(
        Output(f"{prefijo}wgp-grafica", "figure"),
        Input(store_id, "data"),
        Input(store_proy_id, "data"),
        prevent_initial_call=True
    )
    def actualizar_figura(data, data_proy):
        if not data:
            return _figura_vacia()

        modelo = [r for r in (data_proy or []) if not r.get("sensibilidad")]
        sensi  = [r for r in (data_proy or []) if r.get("sensibilidad")]

        fig = go.Figure()
        for i, (nombre, key) in enumerate(cols_y.items()):
            color       = COLORES[i % len(COLORES)]
            color_sensi = COLORES_SENSI[i % len(COLORES_SENSI)]
            dias = [r.get(col_x) for r in data]
            vals = [r.get(key) for r in data]

            # Línea real
            fig.add_trace(go.Scatter(
                x=dias, y=vals,
                mode="lines+markers+text",
                name=nombre,
                line=dict(color=color, width=2),
                marker=dict(size=5, color=color),
                text=[round(float(v), 2) if v else "" for v in vals],
                textposition="top center",
                textfont=dict(size=10, color="white")
            ))

            # Línea proyección modelo — punteada mismo color
            if modelo:
                dias_m      = [r.get(col_x) for r in modelo]
                vals_m      = [r.get(key) for r in modelo]
                dias_m_full = [dias[-1]] + dias_m
                vals_m_full = [vals[-1]] + vals_m
                fig.add_trace(go.Scatter(
                    x=dias_m_full, y=vals_m_full,
                    mode="lines+markers",
                    name=f"{nombre} proy.",
                    line=dict(color=color, width=1.5, dash="dot"),
                    marker=dict(size=7, color=color),
                    opacity=0.8
                ))

            # Línea sensibilidad — punteada color distinto diamonds
            if sensi:
                dias_s      = [r.get(col_x) for r in sensi]
                vals_s      = [r.get(key) for r in sensi]
                dias_s_full = [dias[-1]] + dias_s
                vals_s_full = [vals[-1]] + vals_s
                fig.add_trace(go.Scatter(
                    x=dias_s_full, y=vals_s_full,
                    mode="lines+markers",
                    name=f"{nombre} sensi.",
                    line=dict(color=color_sensi, width=1.5, dash="dash"),
                    marker=dict(size=7, color=color_sensi, symbol="diamond"),
                    opacity=0.9
                ))
        valores_y = []
        for r in data:
            for key in cols_y.values():
                v = r.get(key)
                if v is not None:
                    valores_y.append(v)
        for r in (modelo + sensi):
            for key in cols_y.values():
                v = r.get(key)
                if v is not None:
                    valores_y.append(v)
        yaxis_cfg = dict(showgrid=True, gridcolor="rgba(255,255,255,0.08)",
                         showline=True, linewidth=1, linecolor="rgba(255,255,255,0.2)", mirror=True,
                         color="white")
        if valores_y:
            y_min = min(valores_y)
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
                      title="Días", color="white"),
            yaxis=yaxis_cfg,
            legend=dict(orientation="h", yanchor="bottom", y=-0.35,
                       xanchor="left", x=0, font=dict(size=11, color="#ffffff")),
            showlegend=True
        )
        return fig

    @app.callback(
        Output(f"{prefijo}wgp-modal", "is_open"),
        Input(f"{prefijo}wgp-btn-expandir", "n_clicks"),
        State(f"{prefijo}wgp-modal", "is_open"),
        prevent_initial_call=True
    )
    def toggle_modal(n, is_open):
        return not is_open if n else is_open

    @app.callback(
        Output(f"{prefijo}wgp-grafica-modal", "figure"),
        Input(f"{prefijo}wgp-grafica", "figure"),
        prevent_initial_call=True
    )
    def sincronizar_modal(figura):
        if not figura:
            return dash.no_update
        figura["layout"]["height"] = 500
        return figura