# modules/control_costos/planificador/logica/orquestador_sensibilidad.py
from .procesador_sensibilidad import ProcesadorSensibilidad
from .orquestador_simulador import OrquestadorSimulador


class OrquestadorSensibilidad:

    def __init__(self):
        self.procesador  = ProcesadorSensibilidad()
        self.orq_sim     = OrquestadorSimulador()

    def calcular(self, data, inputs):
        precios = self.orq_sim.obtener_precios_vigentes()

        def buscar_precio_fn(gramos, tipo):
            return self.orq_sim._buscar_precio(gramos, tipo, precios)

        return self.procesador.procesar(data, inputs, buscar_precio_fn, precios=precios)