# modules/control_costos/planificador/componentes/modal_cosecha/boton_aceptar/boton_aceptar.py
from dash import html, Input, Output, State, no_update
import dash_bootstrap_components as dbc

MAX_RALEOS = 5


def boton_aceptar_layout(prefijo=""):
    return html.Div([
        dbc.Button(
            [html.I(className="fas fa-check me-2"), "Aceptar y calcular"],
            id=f"{prefijo}btn-aceptar",
            color="primary",
            n_clicks=0
        ),
        dbc.Tooltip(
            id=f"{prefijo}tooltip-aceptar",
            target=f"{prefijo}btn-aceptar",
            is_open=False,
            children=""
        )
    ])


def boton_aceptar_callbacks(app, prefijo="", orquestador=None):

    outputs = [
        Output(f"{prefijo}store-datos-cosecha", "data"),
        Output(f"{prefijo}tooltip-aceptar", "children"),
        Output(f"{prefijo}tooltip-aceptar", "is_open"),
        Output(f"{prefijo}modal-cosecha", "is_open", allow_duplicate=True),
    ]

    @app.callback(
        outputs,
        Input(f"{prefijo}btn-aceptar", "n_clicks"),
        State(f"{prefijo}input-cap-dia", "value"),
        State(f"{prefijo}input-fca", "value"),
        State(f"{prefijo}input-precio-bal", "value"),
        State(f"{prefijo}input-cam-pre", "value"),
        State(f"{prefijo}input-cam-eng", "value"),
        State(f"{prefijo}input-precio-larva", "value"),
        State(f"{prefijo}input-dias", "value"),
        State(f"{prefijo}input-hectareas", "value"),
        State(f"{prefijo}toggle-precios-bd", "value"),
        State(f"{prefijo}num-raleos", "value"),
        *[State(f"{prefijo}cam-raleo-{i}", "value") for i in range(1, MAX_RALEOS + 1)],
        *[State(f"{prefijo}gr-raleo-{i}", "value") for i in range(1, MAX_RALEOS + 1)],
        *[State(f"{prefijo}precio-raleo-{i}", "value") for i in range(1, MAX_RALEOS + 1)],
        *[State(f"{prefijo}tipo-raleo-{i}", "value") for i in range(1, MAX_RALEOS + 1)],
        State(f"{prefijo}cam-pesca", "value"),
        State(f"{prefijo}gr-pesca", "value"),
        State(f"{prefijo}precio-pesca", "value"),
        State(f"{prefijo}tipo-pesca", "value"),
        State(f"{prefijo}switch-usar-precria", "value"),
        State(f"{prefijo}store-datos-precria", "data"),
        prevent_initial_call=True
    )
    def aceptar(n, cap_dia, fca, precio_bal, cam_pre, cam_eng, precio_larva,
                dias, hectareas, precios_bd, num_raleos, *args):
        if not n:
            return None, "", False, False

        if any(v is None for v in [cap_dia, fca, precio_bal, cam_pre, cam_eng, precio_larva, dias, hectareas]):
            return no_update, "Complete todos los datos de cosecha", True, True

        num_raleos = int(num_raleos or 1)
        desde_bd = bool(precios_bd)

        cams_r    = list(args[0:MAX_RALEOS])
        grs_r     = list(args[MAX_RALEOS:MAX_RALEOS*2])
        precios_r = list(args[MAX_RALEOS*2:MAX_RALEOS*3])
        tipos_r   = list(args[MAX_RALEOS*3:MAX_RALEOS*4])
        cam_p, gr_p, precio_p, tipo_p = args[MAX_RALEOS*4], args[MAX_RALEOS*4+1], args[MAX_RALEOS*4+2], args[MAX_RALEOS*4+3]

        for i in range(num_raleos):
            if any(v is None for v in [cams_r[i], grs_r[i]]):
                return no_update, "Complete todos los datos de cosecha", True, True
            if not desde_bd and precios_r[i] is None:
                return no_update, "Complete todos los datos de cosecha", True, True

        if any(v is None for v in [cam_p, gr_p]):
            return no_update, "Complete todos los datos de cosecha", True, True
        if not desde_bd and precio_p is None:
            return no_update, "Complete todos los datos de cosecha", True, True

        inputs = {
            "cap_dia": cap_dia, "fca": fca, "precio_bal": precio_bal,
            "cam_m2_pre": cam_pre, "cam_m2_eng": cam_eng,
            "precio_larva_millar": precio_larva, "dias": dias, "hectareas": hectareas
        }

        eventos_raw = []
        for i in range(num_raleos):
            eventos_raw.append({
                "label": f"Raleo {i+1}",
                "cam_m2": cams_r[i],
                "gramos": grs_r[i],
                "precio": precios_r[i],
                "tipo":   tipos_r[i]
            })
        eventos_raw.append({
            "label":  "Pesca final",
            "cam_m2": cam_p,
            "gramos": gr_p,
            "precio": precio_p,
            "tipo":   tipo_p
        })

        # Los ultimos 2 args son switch y store_precria
        switch_precria = args[-2]
        store_precria  = args[-1]
        usar_precria = bool(switch_precria)

        if usar_precria and not store_precria:
            return no_update, "Calcule precria primero", True, True

        resultado = orquestador.calcular(inputs, eventos_raw, desde_bd)
        resultado["hectareas"] = hectareas
        resultado["dias"] = dias

        if usar_precria and store_precria:
            costo_total_pre = store_precria.get("costo_total_pre", 0)
            costo_transferencia = costo_total_pre - resultado["costo_larva"]
            resultado["costo_transferencia"] = round(costo_transferencia, 2)
            resultado["costo_total"] = round(
                resultado["costo_larva"] + resultado["costo_balanceado"]
                + resultado["costo_cap"] + costo_transferencia, 2)
            lt = resultado["libras_total"]
            ct = resultado["costo_total"]
            vt = resultado["venta_total"]
            resultado["costo_libra"] = round(ct / lt, 4) if lt else 0
            resultado["resultado"]   = round(vt - ct, 2)
            resultado["roe"]         = round((vt - ct) / ct * 100, 2) if ct else 0
            resultado["roe_anual"]   = round(resultado["roe"] * 365 / dias, 2) if dias else 0

        return resultado, "", False, False