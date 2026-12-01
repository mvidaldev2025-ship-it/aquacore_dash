# modules/control_costos/planificador/logica/procesador_sensibilidad.py
from .calculos_sensibilidad import CalculosSensibilidad

class ProcesadorSensibilidad:

    def __init__(self):
        self.calculos = CalculosSensibilidad()

    def procesar(self, data, inputs, buscar_precio_fn):
        cap_limite     = self.calculos.cap_dia_limite(data, inputs)
        pbal_limite    = self.calculos.precio_bal_limite(data, inputs)
        fca_limite     = self.calculos.fca_limite(data, inputs)
        dias_limite    = self.calculos.dias_limite(data, inputs)
        sob_eng_lim, _ = self.calculos.sobrevivencia_limite(data, inputs)
        gr_pos, gr_neg = self.calculos.gramos_pesca_limite(data, inputs, buscar_precio_fn)
        gramos_actual  = next((ev['gramos'] for ev in data['eventos'] if 'Pesca' in ev['label']), 0)

        def variacion(actual, limite):
            if actual == 0:
                return 0
            return (limite - actual) / abs(actual) * 100

        def color(pct):
            if data['resultado'] <= 0:
                return "rojo"
            pct = abs(pct)
            if pct <= 5:
                return "rojo"
            elif pct <= 20:
                return "naranja"
            return "verde"

        if gr_pos == "N/A":
            limite_gr = "N/A"
            var_gr = 0
        else:
            limite_gr = f"{gr_pos:.1f} → {gr_neg:.1f}"
            var_gr = variacion(gramos_actual, gr_pos)

        resultados = [
            {
                "variable":  "CAP día",
                "actual":    f"${inputs['cap_dia']:.2f}",
                "limite":    f"${cap_limite:.2f}",
                "variacion": variacion(inputs['cap_dia'], cap_limite),
                "color":     color(variacion(inputs['cap_dia'], cap_limite))
            },
            {
                "variable":  "Precio balanceado",
                "actual":    f"${inputs['precio_bal']:.2f}",
                "limite":    f"${pbal_limite:.2f}",
                "variacion": variacion(inputs['precio_bal'], pbal_limite),
                "color":     color(variacion(inputs['precio_bal'], pbal_limite))
            },
            {
                "variable":  "FCA",
                "actual":    f"{inputs['fca']:.2f}",
                "limite":    f"{fca_limite:.2f}",
                "variacion": variacion(inputs['fca'], fca_limite),
                "color":     color(variacion(inputs['fca'], fca_limite))
            },
            {
                "variable":  "Días",
                "actual":    f"{inputs['dias']}",
                "limite":    f"{dias_limite:.1f}",
                "variacion": variacion(inputs['dias'], dias_limite),
                "color":     color(variacion(inputs['dias'], dias_limite))
            },
            {
                "variable":  "Sob. engorde",
                "actual":    f"{data['sob_engorde']:.2f}%",
                "limite":    f"{sob_eng_lim:.2f}%",
                "variacion": variacion(data['sob_engorde'], sob_eng_lim),
                "color":     color(variacion(data['sob_engorde'], sob_eng_lim))
            },
            {
                "variable":  "Gramos pesca",
                "actual":    f"{gramos_actual:.2f}",
                "limite":    limite_gr,
                "variacion": var_gr,
                "color":     color(var_gr)
            },
        ]

        return sorted(resultados, key=lambda x: abs(x['variacion']))