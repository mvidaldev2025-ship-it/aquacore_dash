# modules/gestion_datos/procesador_precios_camaron.py
from modules.gestion_datos.etl_db_precios_camaron import EtlDbPreciosCamaron


class ProcesadorPreciosCamaron:

    def __init__(self):
        self.etl = EtlDbPreciosCamaron()

    def obtener_lotes(self):
        try:
            return self.etl.obtener_lotes()
        except Exception as e:
            print(f"[ProcesadorPreciosCamaron] Error obtener_lotes: {e}")
            return []

    def obtener_por_empacadora_fecha(self, empacadora: str, fecha: str):
        try:
            return self.etl.obtener_por_empacadora_fecha(empacadora, fecha)
        except Exception as e:
            print(f"[ProcesadorPreciosCamaron] Error obtener_por_empacadora_fecha: {e}")
            return []

    def obtener_vigente_empacadora(self, empacadora: str):
        try:
            return self.etl.obtener_vigente_empacadora(empacadora)
        except Exception as e:
            print(f"[ProcesadorPreciosCamaron] Error obtener_vigente_empacadora: {e}")
            return []

    def guardar_lote(self, empacadora: str, fecha: str, precios: list):
        try:
            from datetime import date
            fecha_obj = date.fromisoformat(fecha)
            registros = []
            for p in precios:
                registros.append({
                    "empacadora": empacadora,
                    "fecha": fecha_obj,
                    "tipo": p["tipo"],
                    "talla": p["talla"],
                    "gr_min": float(p["gr_min"]),
                    "gr_max": float(p["gr_max"]),
                    "precio_lb": float(p["precio_lb"])
                })
            self.etl.insertar_lote(registros)
            return True, "Precios guardados correctamente"
        except Exception as e:
            print(f"[ProcesadorPreciosCamaron] Error guardar_lote: {e}")
            return False, str(e)

    def borrar_lote(self, empacadora: str, fecha: str):
        try:
            self.etl.borrar_lote(empacadora, fecha)
            return True, "Eliminado correctamente"
        except Exception as e:
            print(f"[ProcesadorPreciosCamaron] Error borrar_lote: {e}")
            return False, str(e)
        
    def obtener_todos(self):
        try:
            return self.etl.obtener_todos()
        except Exception as e:
            print(f"[ProcesadorPreciosCamaron] Error obtener_todos: {e}")
            return []