# modules/control_costos/planificador/logica/procesador_precria.py
from .calculos_precria import CalculosPrecria


class ProcesadorPrecria:

    def __init__(self):
        self.calculos = CalculosPrecria()

    def procesar(self, inputs):
        c = self.calculos

        hectareas_pre           = float(inputs.get("hectareas_pre", 0))
        cam_pre                 = float(inputs.get("cam_pre", 0))
        sob_pre                 = float(inputs.get("sob_pre", 0))
        gr_trans_pre            = float(inputs.get("gr_trans_pre", 0))
        fca_pre                 = float(inputs.get("fca_pre", 0))
        precio_bal_pre          = float(inputs.get("precio_bal_pre", 0))
        precio_millar_larva_pre = float(inputs.get("precio_millar_larva_pre", 0))
        dias_pre                = float(inputs.get("dias_pre", 0))
        cap_dia_pre             = float(inputs.get("cap_dia_pre", 0))

        siembra             = c.calcular_siembra(cam_pre, hectareas_pre)
        animales_cosechados = c.calcular_animales_cosechados(siembra, sob_pre)
        biomasa_lbs         = c.calcular_biomasa_lbs(animales_cosechados, gr_trans_pre)
        acumulado_lb        = c.calcular_acumulado_lb(animales_cosechados, gr_trans_pre, fca_pre)

        costo_larva_pre    = c.calcular_costo_larva_pre(siembra, precio_millar_larva_pre)
        costo_alimento_pre = c.calcular_costo_alimento_pre(acumulado_lb, precio_bal_pre)
        costo_fijo_pre     = c.calcular_costo_fijo_pre(cap_dia_pre, dias_pre, hectareas_pre)
        costo_total_pre    = c.calcular_costo_total_pre(costo_larva_pre, costo_alimento_pre, costo_fijo_pre)
        costo_millar       = c.calcular_costo_millar(costo_total_pre, animales_cosechados)

        return {
            "siembra":              round(siembra, 0),
            "animales_cosechados":  round(animales_cosechados, 0),
            "biomasa_lbs":          round(biomasa_lbs, 2),
            "acumulado_lb":         round(acumulado_lb, 2),
            "costo_larva_pre":      round(costo_larva_pre, 2),
            "costo_alimento_pre":   round(costo_alimento_pre, 2),
            "costo_fijo_pre":       round(costo_fijo_pre, 2),
            "costo_total_pre":      round(costo_total_pre, 2),
            "costo_millar":         round(costo_millar, 2),
            "inputs_pre":           inputs,
        }
