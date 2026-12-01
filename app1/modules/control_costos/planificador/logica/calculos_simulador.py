# modules/control_costos/planificador/logica/calculos_simulador.py


class CalculosSimulador:

    def calcular_libras_evento(self, cam_m2, gramos, hectareas):
        return (cam_m2 * 10000 * gramos * hectareas) / 454

    def calcular_libras_total(self, eventos):
        return sum(e["libras"] for e in eventos)

    def calcular_venta_evento(self, libras_evento, precio_evento):
        return libras_evento * precio_evento

    def calcular_venta_total(self, eventos):
        return sum(e["venta"] for e in eventos)

    def calcular_costo_larva(self, cam_m2_pre, precio_larva_millar, hectareas):
        return (cam_m2_pre * 10000 / 1000) * precio_larva_millar * hectareas

    def calcular_costo_balanceado(self, libras_total, fca, precio_bal):
        return libras_total * fca * precio_bal

    def calcular_costo_cap(self, cap_dia, dias, hectareas):
        return cap_dia * dias * hectareas

    def calcular_costo_total(self, costo_larva, costo_balanceado, costo_cap):
        return costo_larva + costo_balanceado + costo_cap

    def calcular_gramos_neto(self, eventos):
        libras_total = self.calcular_libras_total(eventos)
        if libras_total == 0:
            return 0
        return sum(e["libras"] * e["gramos"] for e in eventos) / libras_total

    def calcular_sobrevivencia_engorde(self, cam_total_pescado, cam_m2_eng):
        if cam_m2_eng == 0:
            return 0
        return cam_total_pescado / cam_m2_eng

    def calcular_sobrevivencia_neta(self, cam_total_pescado, cam_m2_pre):
        if cam_m2_pre == 0:
            return 0
        return cam_total_pescado / cam_m2_pre

    def calcular_costo_libra(self, costo_total, libras_total):
        if libras_total == 0:
            return 0
        return costo_total / libras_total

    def calcular_precio_promedio(self, venta_total, libras_total):
        if libras_total == 0:
            return 0
        return venta_total / libras_total

    def calcular_resultado(self, venta_total, costo_total):
        return venta_total - costo_total

    def calcular_roe(self, resultado, costo_total):
        if costo_total == 0:
            return 0
        return resultado / costo_total

    def calcular_roe_anual(self, roe, dias):
        if dias == 0:
            return 0
        return roe * 365 / dias