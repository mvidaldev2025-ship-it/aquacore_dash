# modules/control_costos/planificador/logica/calculos_precria.py
"""
Cálculos puros de precría — sin dependencias de Dash ni BD.
"""


class CalculosPrecria:

    def calcular_siembra(self, cam_pre, hectareas_pre):
        return cam_pre * 1

    def calcular_animales_cosechados(self, siembra, sob_pre):
        return siembra * (sob_pre / 100)

    def calcular_biomasa_lbs(self, animales_cosechados, gr_trans_pre):
        return (animales_cosechados * gr_trans_pre) / 454

    def calcular_acumulado_lb(self, animales_cosechados, gr_trans_pre, fca_pre):
        biomasa_lb = animales_cosechados * gr_trans_pre / 454
        return biomasa_lb * fca_pre

    def calcular_costo_larva_pre(self, siembra, precio_millar_larva_pre):
        return (siembra / 1000) * precio_millar_larva_pre

    def calcular_costo_alimento_pre(self, acumulado_lb, precio_bal_pre):
        return acumulado_lb * precio_bal_pre

    def calcular_costo_fijo_pre(self, cap_dia_pre, dias_pre, hectareas_pre):
        return cap_dia_pre * dias_pre * hectareas_pre

    def calcular_costo_total_pre(self, costo_larva_pre, costo_alimento_pre, costo_fijo_pre):
        return costo_larva_pre + costo_alimento_pre + costo_fijo_pre

    def calcular_costo_millar(self, costo_total_pre, animales_cosechados):
        if animales_cosechados == 0:
            return 0
        return costo_total_pre / (animales_cosechados / 1000)
