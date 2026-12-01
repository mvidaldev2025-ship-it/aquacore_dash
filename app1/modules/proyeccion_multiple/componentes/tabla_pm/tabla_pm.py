# modules/proyeccion_multiple/componentes/tabla_pm/tabla_pm.py
from dash import html, Input, Output
import dash_ag_grid as dag
from collections import defaultdict


def _construir_filas(datos: list) -> list:
    filas = []
    id_counter = 0
    por_corrida = defaultdict(list)
    for d in datos:
        por_corrida[d["corrida"]].append(d)

    total_lb = total_c_total = total_v_total = total_utilidad = 0

    for corrida, piscinas in por_corrida.items():
        n = len(piscinas)
        filas.append({
            "_id": f"h_{id_counter}",
            "tipo_fila": "header",
            "lote_piscina": f"▸  {corrida}   ·   {n} piscina{'s' if n != 1 else ''}",
        })
        id_counter += 1

        sub_lb = sub_c_total = sub_v_total = sub_utilidad = 0

        for p in piscinas:
            es_pre = p.get("gr") is None
            lb       = float(p.get("lb") or 0)
            c_total  = float(p.get("c_total") or 0)
            v_total  = float(p.get("v_total") or 0)
            utilidad = float(p.get("utilidad") or 0)
            sob      = p.get("sob")
            margen   = p.get("margen")

            if not es_pre:
                sub_lb       += lb
                sub_c_total  += c_total
                sub_v_total  += v_total
                sub_utilidad += utilidad
            else:
                sub_c_total  += c_total

            filas.append({
                "_id":          f"d_{id_counter}",
                "tipo_fila":    "detalle",
                "lote_piscina": p.get("piscina"),
                "ha":           round(float(p.get("ha")), 1) if p.get("ha") else None,
                "dia":          p.get("dia"),
                "gr":           round(float(p.get("gr")), 2) if not es_pre and p.get("gr") else None,
                "sob":          round(float(sob) * 100, 1) if not es_pre and sob and str(sob) != '-' else None,
                "lb":           round(lb, 2) if not es_pre and lb else None,
                "lb_ha":        round(float(p.get("lb_ha")), 2) if not es_pre and p.get("lb_ha") else None,
                "c_libra":      round(float(p.get("c_libra")), 4) if not es_pre and p.get("c_libra") and str(p.get("c_libra")) != '-' else None,
                "p_libra":      round(float(p.get("p_libra")), 4) if not es_pre and p.get("p_libra") and str(p.get("p_libra")) != '-' else None,
                "c_total":      round(c_total) if c_total else None,
                "v_total":      round(v_total) if not es_pre and v_total else None,
                "utilidad":     round(utilidad) if not es_pre and utilidad else None,
                "margen":       round(float(margen) * 100, 1) if not es_pre and margen and str(margen) != '-' else None,
                "m_anual":      None,
                "observacion":  p.get("observacion"),
                "cap_real":     p.get("cap_real"),
            })
            id_counter += 1

        sub_margen = round((sub_utilidad / sub_v_total) * 100, 1) if sub_v_total else None
        filas.append({
            "_id":          f"s_{id_counter}",
            "tipo_fila":    "subtotal",
            "lote_piscina": f"Σ  {corrida}  ({n} piscinas)",
            "lb":      round(sub_lb) if sub_lb else None,
            "c_total": round(sub_c_total) if sub_c_total else None,
            "v_total": round(sub_v_total) if sub_v_total else None,
            "utilidad": round(sub_utilidad) if sub_utilidad else None,
            "margen":  sub_margen,
        })
        id_counter += 1

        total_lb       += sub_lb
        total_c_total  += sub_c_total
        total_v_total  += sub_v_total
        total_utilidad += sub_utilidad

    total_margen = round((total_utilidad / total_v_total) * 100, 1) if total_v_total else None
    filas.append({
        "_id":          f"t_{id_counter}",
        "tipo_fila":    "total",
        "lote_piscina": f"◆  TOTAL GENERAL   ·   {len(datos)} piscinas",
        "lb":      round(total_lb) if total_lb else None,
        "c_total": round(total_c_total) if total_c_total else None,
        "v_total": round(total_v_total) if total_v_total else None,
        "utilidad": round(total_utilidad) if total_utilidad else None,
        "margen":  total_margen,
    })
    return filas


def tabla_pm_layout(prefijo=""):
    col_num = {
        "resizable": True,
        "sortable": False,
        "filter": False,
        "type": "numericColumn",
    }

    def col(field, header, width, fmt="num", hide=False):
        base = {
            "headerName": header,
            "field": field,
            "width": width,
            "hide": hide,
            "resizable": True,
            "sortable": False,
            "filter": False,
            "type": "numericColumn",
            "cellStyle": {
                "function": """
                    var t = params.data ? params.data.tipo_fila : '';
                    var base = {fontSize: '12px', textAlign: 'right'};
                    if (t === 'header') return null;
                    if (t === 'subtotal') return Object.assign(base, {fontWeight:'700', color:'#185FA5'});
                    if (t === 'total')    return Object.assign(base, {fontWeight:'700', color:'#ffffff'});
                    return base;
                """
            },
        }
        if fmt == "money":
            base["valueFormatter"] = {"function": "params.value != null ? '$' + params.value.toLocaleString() : '—'"}
        elif fmt == "dec2":
            base["valueFormatter"] = {"function": "params.value != null ? params.value.toFixed(2) : '—'"}
        elif fmt == "dec4":
            base["valueFormatter"] = {"function": "params.value != null ? '$' + params.value.toFixed(4) : '—'"}
        elif fmt == "pct":
            base["valueFormatter"] = {"function": "params.value != null ? params.value.toFixed(1) + '%' : '—'"}
        elif fmt == "num":
            base["valueFormatter"] = {"function": "params.value != null ? params.value.toLocaleString() : '—'"}
        return base

    def col_util(field, header, width, fmt="pct"):
        c = col(field, header, width, fmt)
        c["cellStyle"] = {
            "function": """
                var t = params.data ? params.data.tipo_fila : '';
                var base = {fontSize:'12px', textAlign:'right', fontWeight:'600'};
                if (t === 'header') return null;
                if (t === 'total') base['color'] = params.value != null && params.value >= 0 ? '#7FFFD4' : '#FFB0AF';
                else base['color'] = params.value != null && params.value >= 0 ? '#1D9E75' : '#E24B4A';
                if (t === 'subtotal') base['color'] = params.value != null && params.value >= 0 ? '#1D9E75' : '#E24B4A';
                return base;
            """
        }
        if fmt == "money":
            c["valueFormatter"] = {"function": "params.value != null ? '$' + params.value.toLocaleString() : '—'"}
        elif fmt == "pct":
            c["valueFormatter"] = {"function": "params.value != null ? params.value.toFixed(1) + '%' : '—'"}
        return c

    return html.Div([
        dag.AgGrid(
            id=f"{prefijo}pm-tabla",
            rowData=[],
            columnDefs=[
                {
                    "headerName": "Lote / Piscina",
                    "field": "lote_piscina",
                    "pinned": "left",
                    "width": 210,
                    "resizable": True,
                    "cellStyle": {
                        "function": """
                            var t = params.data ? params.data.tipo_fila : '';
                            if (t === 'header')   return {backgroundColor:'#1a1a2e', color:'#7F77DD', fontWeight:'700', fontSize:'12px', paddingLeft:'10px'};
                            if (t === 'subtotal') return {backgroundColor:'#EAEFF5', color:'#185FA5', fontWeight:'700', fontSize:'11px', paddingLeft:'10px'};
                            if (t === 'total')    return {backgroundColor:'#1a1a2e', color:'#ffffff', fontWeight:'700', fontSize:'12px', paddingLeft:'10px'};
                            return {fontSize:'12px', paddingLeft:'24px', color:'#1C1F2A'};
                        """
                    },
                },
                col("ha",       "Ha",      65,  "dec2"),
                col("dia",      "Día",     60,  "num"),
                col("gr",       "Gr",      65,  "dec2"),
                col("sob",      "Sob%",    75,  "pct"),
                col("lb",       "Lb",      95,  "num"),
                col("lb_ha",    "Lb/Ha",   80,  "dec2"),
                col("c_libra",  "C.Libra", 85,  "dec4"),
                col("p_libra",  "P.Libra", 85,  "dec4"),
                col("c_total",  "C.Total", 100, "money"),
                col("v_total",  "V.Total", 100, "money"),
                col_util("utilidad", "Utilidad", 100, "money"),
                col_util("margen",   "Margen",    80, "pct"),
                col("m_anual",  "M.Anual", 85,  "pct"),
                {
                    "headerName": "Observación",
                    "field": "observacion",
                    "width": 110,
                    "resizable": True,
                    "cellStyle": {
                        "function": """
                            var t = params.data ? params.data.tipo_fila : '';
                            if (t === 'header') return null;
                            if (t === 'total')  return {color:'#ffffff', fontSize:'12px'};
                            return {fontSize:'12px', color:'#6B7280'};
                        """
                    },
                },
                col("cap_real", "CAP Real $/Ha/día", 130, "dec2", hide=True),
            ],
            getRowStyle={
                "function": """
                    var t = params.data ? params.data.tipo_fila : '';
                    if (t === 'header')   return {backgroundColor: '#1a1a2e'};
                    if (t === 'subtotal') return {backgroundColor: '#EAEFF5'};
                    if (t === 'total')    return {backgroundColor: '#1a1a2e'};
                    return {};
                """
            },
            defaultColDef={
                "resizable": True,
                "sortable": False,
                "filter": False,
            },
            dashGridOptions={
                "animateRows": True,
                "suppressMovableColumns": True,
                "headerHeight": 40,
                "getRowId": {"function": "params.data._id"},
            },
            style={"height": "550px", "width": "100%"},
            className="ag-theme-alpine",
        )
    ], style={"marginTop": "12px"})


def tabla_pm_callbacks(app, prefijo="", orquestador=None):

    @app.callback(
        Output(f"{prefijo}pm-tabla", "rowData"),
        Input(f"{prefijo}pm-store-consulta", "data"),
        prevent_initial_call=True
    )
    def cargar_datos(store):
        if not store or orquestador is None:
            return []
        empresa  = store.get("empresa")
        sector   = store.get("sector")
        corridas = store.get("corridas", [])
        if not empresa or not sector or not corridas:
            return []
        datos = orquestador.obtener_datos_actuales(empresa, sector, corridas)
        print(f"[tabla_pm] keys: {list(datos[0].keys())}")
        print(f"[tabla_pm] primera fila: {datos[0]}")
        if not datos:
            return []
        return _construir_filas(datos)