# modules/control_costos/planificador/logica/calculos_sensibilidad.py


class CalculosSensibilidad:

    def cap_dia_limite(self, data, inputs):
        ct_trans = data.get('costo_transferencia', 0)
        num = data['venta_total'] - data['costo_larva'] - data['costo_balanceado'] - ct_trans
        den = inputs['dias'] * inputs['hectareas']
        return num / den if den != 0 else 0

    def precio_bal_limite(self, data, inputs):
        ct_trans = data.get('costo_transferencia', 0)
        num = data['venta_total'] - data['costo_larva'] - data['costo_cap'] - ct_trans
        den = data['libras_total'] * inputs['fca']
        return num / den if den != 0 else 0

    def fca_limite(self, data, inputs):
        ct_trans = data.get('costo_transferencia', 0)
        num = data['venta_total'] - data['costo_larva'] - data['costo_cap'] - ct_trans
        den = data['libras_total'] * inputs['precio_bal']
        return num / den if den != 0 else 0

    def dias_limite(self, data, inputs):
        ct_trans = data.get('costo_transferencia', 0)
        num = data['venta_total'] - data['costo_larva'] - data['costo_balanceado'] - ct_trans
        den = inputs['cap_dia'] * inputs['hectareas']
        return num / den if den != 0 else 0

    def sobrevivencia_limite(self, data, inputs):
        venta_raleos  = sum(ev['venta']  for ev in data['eventos'] if 'Raleo' in ev['label'])
        cam_m2_raleos = sum(ev['cam_m2'] for ev in data['eventos'] if 'Raleo' in ev['label'])
        precio_pesca  = next((ev['precio'] for ev in data['eventos'] if 'Pesca' in ev['label']), 0)
        gramos_pesca  = next((ev['gramos'] for ev in data['eventos'] if 'Pesca' in ev['label']), 0)

        if precio_pesca == 0 or gramos_pesca == 0:
            return 0, 0

        cam_m2_pesca_limite = (454 / 10000) * (1 / gramos_pesca) * (data['costo_total'] - venta_raleos) / precio_pesca / inputs['hectareas']

        cam_total_limite = cam_m2_pesca_limite + cam_m2_raleos
        
        sob_engorde_limite = cam_total_limite / inputs['cam_m2_eng'] * 100 if inputs['cam_m2_eng'] != 0 else 0
        sob_neta_limite    = cam_total_limite / inputs['cam_m2_pre'] * 100 if inputs['cam_m2_pre'] != 0 else 0

        return sob_engorde_limite, sob_neta_limite
    def gramos_pesca_limite(self, data, inputs, buscar_precio_fn):
        libras_pesca  = next((ev['libras'] for ev in data['eventos'] if 'Pesca' in ev['label']), 0)
        libras_raleos = sum(ev['libras'] for ev in data['eventos'] if 'Raleo' in ev['label'])
        venta_raleos  = sum(ev['venta'] for ev in data['eventos'] if 'Raleo' in ev['label'])
        tipo_pesca    = next((ev.get('tipo', 'entero') for ev in data['eventos'] if 'Pesca' in ev['label']), 'entero')
        gramos_actual = next((ev['gramos'] for ev in data['eventos'] if 'Pesca' in ev['label']), 0)
        libras_total  = libras_raleos + libras_pesca

        costo_fijo = data['costo_larva'] + data['costo_cap']
        costo_bal  = libras_total * inputs['fca'] * inputs['precio_bal']
        costo_total = costo_fijo + costo_bal

        def calcular_utilidad(gr):
            precio = buscar_precio_fn(gr, tipo_pesca)
            venta  = venta_raleos + libras_pesca * precio
            return venta - costo_total

        utilidad_actual = calcular_utilidad(gramos_actual)

        if utilidad_actual > 0:
        # Bajar gramos manteniendo libras fijas
            gr = gramos_actual
            ultimo_positivo = gramos_actual
            while gr > 0.1:
                gr = round(gr - 0.1, 2)
                if calcular_utilidad(gr) <= 0:
                    return ultimo_positivo, gr
                ultimo_positivo = gr
            return "N/A", "N/A"
        else:
        # Subir gramos manteniendo libras fijas
            gr = gramos_actual
            ultimo_negativo = gramos_actual
            while gr < 200:
                gr = round(gr + 0.1, 2)
                if calcular_utilidad(gr) >= 0:
                    return gr, ultimo_negativo
                ultimo_negativo = gr
            return "N/A", "N/A"
    def buscar_talla_minima(self, precio_minimo, precios):
        resultado = []
        for tipo, factor in [("entero", 0.95), ("cola", 0.65)]:
            precios_tipo = sorted(
                [p for p in precios if p.get("tipo") == tipo],
                key=lambda p: float(str(p.get("gr_min", 0)))
            )
            encontrado = False
            for p in precios_tipo:
                precio_neto = float(str(p.get("precio_lb", 0))) * factor
                if precio_neto >= precio_minimo:
                    gr_min = p.get("gr_min", "")
                    gr_max = p.get("gr_max", "")
                    letra = "E" if tipo == "entero" else "C"
                    resultado.append(f"{letra}({gr_min}/{gr_max};${precio_neto:.2f})")
                    encontrado = True
                    break
            if not encontrado:
                letra = "E" if tipo == "entero" else "C"
                resultado.append(f"{letra}(N/A)")
        return " | ".join(resultado)
