# modules/control_costos/planificador/logica/procesador_sensibilidad.py
from .calculos_sensibilidad import CalculosSensibilidad

class ProcesadorSensibilidad:

    def __init__(self):
        self.calculos = CalculosSensibilidad()

    def procesar(self, data, inputs, buscar_precio_fn, precios=None):
        cap_limite     = self.calculos.cap_dia_limite(data, inputs)
        pbal_limite    = self.calculos.precio_bal_limite(data, inputs)
        fca_limite     = self.calculos.fca_limite(data, inputs)
        dias_limite    = self.calculos.dias_limite(data, inputs)
        sob_eng_lim, _ = self.calculos.sobrevivencia_limite(data, inputs)
        gramos_actual  = next((ev['gramos'] for ev in data['eventos'] if 'Pesca' in ev['label']), 0)

        venta_raleos = sum(ev['venta'] for ev in data['eventos'] if 'Raleo' in ev['label'])
        libras_pesca = next((ev['libras'] for ev in data['eventos'] if 'Pesca' in ev['label']), 0)
        precio_min_pesca = (data['costo_total'] - venta_raleos) / libras_pesca if libras_pesca else 0
        talla_pesca = self.calculos.buscar_talla_minima(precio_min_pesca, precios or [])
        talla_promedio = self.calculos.buscar_talla_minima(data['costo_libra'], precios or [])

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
                "limite":    talla_pesca,
                "variacion": 0,
                "color":     "verde"
            },
            {
                "variable":  "Gr promedio pond.",
                "actual":    f"{data['gramos_neto']:.2f}",
                "limite":    talla_promedio,
                "variacion": 0,
                "color":     "verde"
            },
        ]

        return sorted(resultados, key=lambda x: abs(x['variacion']))