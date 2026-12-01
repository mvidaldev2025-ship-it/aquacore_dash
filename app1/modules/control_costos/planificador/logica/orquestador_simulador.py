# modules/control_costos/planificador/logica/orquestador_simulador.py
from .procesador_simulador import ProcesadorSimulador
from modules.gestion_datos.orquestador_precios_camaron import OrquestadorPreciosCamaron


class OrquestadorSimulador:

    def __init__(self):
        self.procesador  = ProcesadorSimulador()
        self.orq_precios = OrquestadorPreciosCamaron()

    def obtener_precios_vigentes(self):
        todos = self.orq_precios.obtener_todos()
        fechas_max = {}
        for p in todos:
            emp = p["empacadora"]
            if emp not in fechas_max or p["fecha"] > fechas_max[emp]:
                fechas_max[emp] = p["fecha"]
        return [p for p in todos if p["fecha"] == fechas_max.get(p["empacadora"])]

    def _buscar_precio(self, gramos, tipo, precios):
        precios_tipo = sorted(
            [p for p in precios if p.get("tipo") == tipo],
            key=lambda p: float(str(p.get("gr_min", 0)))
        )
        if not precios_tipo:
            return 0.0

        gr = float(str(gramos))

        if gr < float(str(precios_tipo[0].get("gr_min", 0))):
            return 0.0
        if gr > float(str(precios_tipo[-1].get("gr_max", 999))):
            return float(str(precios_tipo[-1].get("precio_lb", 0)))

        for p in precios_tipo:
            gr_min = float(str(p.get("gr_min", 0)))
            gr_max = float(str(p.get("gr_max", 999)))
            if gr_min <= gr <= gr_max:
                return float(str(p.get("precio_lb", 0)))
        return 0.0

    def aplicar_factor(self, precio, tipo):
        k = 0.05 if tipo == "entero" else 0.35
        return precio * (1 - k)

    def calcular(self, inputs, eventos_raw, desde_bd=True):
        precios = self.obtener_precios_vigentes() if desde_bd else []
        eventos = []
        for ev in eventos_raw:
            gramos = float(ev.get("gramos", 0))
            tipo   = ev.get("tipo", "entero")
            if desde_bd:
                precio_base = self._buscar_precio(gramos, tipo, precios)
                precio      = self.aplicar_factor(precio_base, tipo)
            else:
                precio = float(ev.get("precio", 0))
            eventos.append({
                "label":  ev.get("label", ""),
                "cam_m2": float(ev.get("cam_m2", 0)),
                "gramos": gramos,
                "precio": precio,
                "tipo":   tipo
            })
        return self.procesador.procesar(inputs, eventos)