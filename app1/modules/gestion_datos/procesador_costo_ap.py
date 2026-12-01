# modules/gestion_datos/procesador_costo_ap.py
from modules.gestion_datos.etl_db_costo_ap import EtlDbCostoAp


class ProcesadorCostoAp:

    def __init__(self):
        self.etl = EtlDbCostoAp()

    def obtener_todos(self):
        try:
            return self.etl.obtener_todos()
        except Exception as e:
            print(f"[ProcesadorCostoAp] Error obtener_todos: {e}")
            return []

    def obtener_por_id(self, id: int):
        try:
            return self.etl.obtener_por_id(id)
        except Exception as e:
            print(f"[ProcesadorCostoAp] Error obtener_por_id: {e}")
            return None

    def obtener_vigente_empresa_sector(self, empresa: str, sector: str):
        try:
            return self.etl.obtener_vigente_empresa_sector(empresa, sector)
        except Exception as e:
            print(f"[ProcesadorCostoAp] Error obtener_vigente_empresa_sector: {e}")
            return None

    def guardar(self, datos: dict, id: int = None):
        try:
            if id:
                self.etl.actualizar(id, datos)
            else:
                self.etl.insertar(datos)
            return True, "Guardado correctamente"
        except Exception as e:
            print(f"[ProcesadorCostoAp] Error guardar: {e}")
            return False, str(e)

    def borrar(self, id: int):
        try:
            self.etl.borrar(id)
            return True, "Eliminado correctamente"
        except Exception as e:
            print(f"[ProcesadorCostoAp] Error borrar: {e}")
            return False, str(e)