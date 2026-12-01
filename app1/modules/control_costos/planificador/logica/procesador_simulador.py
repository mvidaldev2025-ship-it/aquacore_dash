# modules/control_costos/planificador/logica/procesador_simulador.py
from .calculos_simulador import CalculosSimulador


class ProcesadorSimulador:

    def __init__(self):
        self.calculos = CalculosSimulador()

    def procesar(self, inputs, eventos, precios_bd=None):
        """
        inputs: dict con cap_dia, fca, precio_bal, cam_m2_pre, cam_m2_eng,
                precio_larva_millar, dias, hectareas
        eventos: lista de dicts con cam_m2, gramos, precio (puede ser None si viene de BD)
        precios_bd: lista de precios desde BD (None si precios son manuales)
        """
        cap_dia             = float(inputs.get("cap_dia", 0))
        fca                 = float(inputs.get("fca", 0))
        precio_bal          = float(inputs.get("precio_bal", 0))
        cam_m2_pre          = float(inputs.get("cam_m2_pre", 0))
        cam_m2_eng          = float(inputs.get("cam_m2_eng", 0))
        precio_larva_millar = float(inputs.get("precio_larva_millar", 0))
        dias                = float(inputs.get("dias", 0))
        hectareas           = float(inputs.get("hectareas", 1))

        # Calcular libras y ventas por evento
        eventos_calculados = []
        for ev in eventos:
            cam_m2  = float(ev.get("cam_m2", 0))
            gramos  = float(ev.get("gramos", 0))
            precio  = float(ev.get("precio", 0))
            label   = ev.get("label", "")

            libras = self.calculos.calcular_libras_evento(cam_m2, gramos, hectareas)
            venta  = self.calculos.calcular_venta_evento(libras, precio)

            eventos_calculados.append({
                "label":  label,
                "cam_m2": cam_m2,
                "gramos": gramos,
                "precio": precio,
                "tipo":   ev.get("tipo", "entero"),
                "libras": round(libras, 2),
                "venta":  round(venta, 2)
            })

        # Totales
        libras_total = self.calculos.calcular_libras_total(eventos_calculados)
        venta_total  = self.calculos.calcular_venta_total(eventos_calculados)

        # Costos
        costo_larva      = self.calculos.calcular_costo_larva(cam_m2_pre, precio_larva_millar, hectareas)
        costo_balanceado = self.calculos.calcular_costo_balanceado(libras_total, fca, precio_bal)
        costo_cap        = self.calculos.calcular_costo_cap(cap_dia, dias, hectareas)
        costo_total      = self.calculos.calcular_costo_total(costo_larva, costo_balanceado, costo_cap)

        # Sobrevivencias
        cam_total_pescado = sum(ev.get("cam_m2", 0) for ev in eventos)
        sob_engorde = self.calculos.calcular_sobrevivencia_engorde(cam_total_pescado, cam_m2_eng)
        sob_neta    = self.calculos.calcular_sobrevivencia_neta(cam_total_pescado, cam_m2_pre)

        # Resultados
        gramos_neto     = self.calculos.calcular_gramos_neto(eventos_calculados)
        costo_libra     = self.calculos.calcular_costo_libra(costo_total, libras_total)
        precio_promedio = self.calculos.calcular_precio_promedio(venta_total, libras_total)
        resultado       = self.calculos.calcular_resultado(venta_total, costo_total)
        roe             = self.calculos.calcular_roe(resultado, costo_total)
        roe_anual       = self.calculos.calcular_roe_anual(roe, dias)

        return {
            "eventos":          eventos_calculados,
            "libras_total":     round(libras_total, 2),
            "venta_total":      round(venta_total, 2),
            "costo_larva":      round(costo_larva, 2),
            "costo_balanceado": round(costo_balanceado, 2),
            "costo_cap":        round(costo_cap, 2),
            "costo_total":      round(costo_total, 2),
            "sob_engorde":      round(sob_engorde * 100, 2),
            "sob_neta":         round(sob_neta * 100, 2),
            "gramos_neto":      round(gramos_neto, 2),
            "costo_libra":      round(costo_libra, 4),
            "precio_promedio":  round(precio_promedio, 4),
            "resultado":        round(resultado, 2),
            "roe":              round(roe * 100, 2),
            "roe_anual":        round(roe_anual * 100, 2),
        }